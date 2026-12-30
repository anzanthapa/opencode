#!/usr/bin/env python3
"""Strip /CreationDate and /M date strings from PDF annotation objects.

Creates an append-only incremental update by appending replacement annotation
objects and a new cross-reference stream to the original PDF bytes.  The
original file is never opened for writing, and an existing output path is
never overwritten.

Usage:
    python3 strip_comment_dates.py INPUT.pdf OUTPUT.pdf [--dry-run]
"""

import argparse
import hashlib
import json
import re
import sys
import zlib
from collections import Counter

PDF_WS = b"\x00\t\n\f\r "
PDF_DELIMS = b"()<>[]{}/%"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def skip_ws(data, i):
    n = len(data)
    while i < n:
        b = data[i]
        if b in PDF_WS:
            i += 1
        elif b == 0x25:  # %
            nl = data.find(b"\n", i)
            cr = data.find(b"\r", i)
            cands = [x for x in (nl, cr) if x != -1]
            if not cands:
                return n
            i = min(cands) + 1
        else:
            break
    return i


def parse_literal_string(data, i):
    if data[i:i + 1] != b"(":
        raise ValueError("expected literal string at %d" % i)
    depth = 0
    j = i
    n = len(data)
    while j < n:
        c = data[j]
        if c == 0x5C:  # backslash
            j += 1
            if j < n:
                if data[j] == 0x0D and j + 1 < n and data[j + 1] == 0x0A:
                    j += 2
                else:
                    j += 1
            continue
        if c == 0x28:  # (
            depth += 1
            j += 1
        elif c == 0x29:  # )
            depth -= 1
            j += 1
            if depth == 0:
                return j
        else:
            j += 1
    raise ValueError("unterminated literal string at %d" % i)


def skip_name(data, i):
    if data[i:i + 1] != b"/":
        raise ValueError("expected name at %d" % i)
    i += 1
    n = len(data)
    while i < n and data[i] not in PDF_WS and data[i] not in PDF_DELIMS:
        i += 1
    return i


def skip_pdf_value(data, i):
    i = skip_ws(data, i)
    if i >= len(data):
        raise ValueError("unexpected EOF in value")
    c = data[i]
    if c == 0x28:  # (
        return parse_literal_string(data, i)
    if c == 0x3C:  # <
        if data[i:i + 2] == b"<<":
            i = skip_ws(data, i + 2)
            while not data.startswith(b">>", i):
                i = skip_name(data, i)
                i = skip_ws(data, i)
                i = skip_pdf_value(data, i)
                i = skip_ws(data, i)
            return i + 2
        end = data.find(b">", i + 1)
        if end == -1:
            raise ValueError("unterminated hex string at %d" % i)
        return end + 1
    if c == 0x5B:  # [
        i = skip_ws(data, i + 1)
        while data[i:i + 1] != b"]":
            i = skip_pdf_value(data, i)
            i = skip_ws(data, i)
        return i + 1
    if c == 0x2F:  # /
        return skip_name(data, i)
    # Regular token (number, boolean, null, or the first token of a reference).
    start = i
    n = len(data)
    while i < n and data[i] not in PDF_WS and data[i] not in PDF_DELIMS:
        i += 1
    if i == start:
        raise ValueError("unexpected delimiter %r at %d" % (data[i:i + 1], i))
    tok = data[start:i]
    if re.fullmatch(rb"[+-]?\d+", tok):
        # Consume the remaining tokens of an indirect reference "n g R".
        j = skip_ws(data, i)
        t2 = j
        while j < n and data[j] not in PDF_WS and data[j] not in PDF_DELIMS:
            j += 1
        if j > t2 and re.fullmatch(rb"\d+", data[t2:j]):
            k = skip_ws(data, j)
            if (k < n and data[k:k + 1] == b"R"
                    and (k + 1 == n or data[k + 1] in PDF_WS or data[k + 1] in PDF_DELIMS)):
                return k + 1
    return i


def parse_top_level_dict(data):
    """Return (entries, end_offset) or None if data does not start with a dict.

    Each entry is (key_name_bytes, key_start, key_end, val_start, val_end).
    Nested dictionaries/arrays/strings are skipped without being treated as
    top-level keys.
    """
    i = skip_ws(data, 0)
    if data[i:i + 2] != b"<<":
        return None
    i += 2
    entries = []
    while True:
        i = skip_ws(data, i)
        if data.startswith(b">>", i):
            return entries, i + 2
        if data[i:i + 1] != b"/":
            raise ValueError("expected dict key at %d" % i)
        key_start = i
        key_end = skip_name(data, i)
        key = data[key_start + 1:key_end]
        i = skip_ws(data, key_end)
        val_start = i
        val_end = skip_pdf_value(data, i)
        entries.append((key, key_start, key_end, val_start, val_end))
        i = val_end


def find_token(data, token, start=0, end=None):
    """Find token with PDF token boundaries (not part of a longer keyword)."""
    if end is None:
        end = len(data)
    pos = start
    boundary = PDF_WS + PDF_DELIMS
    while True:
        pos = data.find(token, pos, end)
        if pos == -1:
            return -1
        before_ok = pos == 0 or data[pos - 1] in boundary
        after = pos + len(token)
        after_ok = after >= len(data) or data[after] in boundary
        if before_ok and after_ok:
            return pos
        pos += 1


def read_direct_object(data, offset, expected_num=None):
    """Read direct object at offset.

    Returns (num, gen, dict_body_bytes, stream_raw_or_None).  For stream
    objects, dict_body_bytes excludes the stream keyword/data.
    """
    m = re.match(rb"(\d+)\s+(\d+)\s+obj\b", data[offset:offset + 80])
    if not m:
        raise ValueError("no direct object header at offset %d" % offset)
    num = int(m.group(1))
    gen = int(m.group(2))
    if expected_num is not None and num != expected_num:
        raise ValueError("object at %d is %d, expected %d" % (offset, num, expected_num))
    p0 = offset + m.end()

    endobj_pos = find_token(data, b"endobj", p0)
    stream_pos = find_token(data, b"stream", p0)
    if stream_pos == -1 or (endobj_pos != -1 and endobj_pos < stream_pos):
        if endobj_pos == -1:
            raise ValueError("no endobj for object %d at %d" % (num, offset))
        return num, gen, data[p0:endobj_pos].strip(), None

    dict_bytes = data[p0:stream_pos].strip()
    stream_start = stream_pos + len(b"stream")
    if data[stream_start:stream_start + 2] == b"\r\n":
        stream_start += 2
    elif data[stream_start:stream_start + 1] in (b"\r", b"\n"):
        stream_start += 1

    lm = re.search(rb"/Length\s+(\d+)\b", dict_bytes)
    if lm:
        length = int(lm.group(1))
        raw = data[stream_start:stream_start + length]
        after = data[stream_start + length:stream_start + length + 20]
        if not re.match(rb"[\r\n]*endstream", after):
            raise ValueError("stream length mismatch for object %d at %d: %r" % (num, offset, after))
    else:
        em = find_token(data, b"endstream", stream_start)
        if em == -1:
            raise ValueError("no endstream for object %d at %d" % (num, offset))
        raw = data[stream_start:em]
        if raw.endswith(b"\r\n"):
            raw = raw[:-2]
        elif raw.endswith(b"\r") or raw.endswith(b"\n"):
            raw = raw[:-1]
    return num, gen, dict_bytes, raw


def png_unpredict(raw, columns):
    out = bytearray()
    prev = bytearray(columns)
    i = 0
    n = len(raw)
    while i < n:
        ft = raw[i]
        i += 1
        row = bytearray(raw[i:i + columns])
        if len(row) != columns:
            raise ValueError("truncated PNG predictor row")
        i += columns
        if ft == 0:
            pass
        elif ft == 1:
            for j in range(1, columns):
                row[j] = (row[j] + row[j - 1]) & 0xFF
        elif ft == 2:
            for j in range(columns):
                row[j] = (row[j] + prev[j]) & 0xFF
        elif ft == 3:
            for j in range(columns):
                a = row[j - 1] if j else 0
                row[j] = (row[j] + ((a + prev[j]) >> 1)) & 0xFF
        elif ft == 4:
            for j in range(columns):
                a = row[j - 1] if j else 0
                b = prev[j]
                c = prev[j - 1] if j else 0
                p = a + b - c
                pa = abs(p - a)
                pb = abs(p - b)
                pc = abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                row[j] = (row[j] + pr) & 0xFF
        else:
            raise ValueError("unsupported PNG predictor filter %d" % ft)
        out.extend(row)
        prev = row
    return bytes(out)


def decode_flate_stream(dict_bytes, raw):
    if b"/FlateDecode" not in dict_bytes:
        raise ValueError("stream is not FlateDecode")
    dec = zlib.decompress(raw)
    dm = re.search(rb"/DecodeParms\s*<<(.*?)>>", dict_bytes, re.S)
    if dm:
        pm = re.search(rb"/Predictor\s+(\d+)", dm.group(1))
        predictor = int(pm.group(1)) if pm else 1
        if predictor >= 10:
            cm = re.search(rb"/Columns\s+(\d+)", dm.group(1))
            if not cm:
                raise ValueError("PNG predictor without /Columns")
            dec = png_unpredict(dec, int(cm.group(1)))
        elif predictor != 1:
            raise ValueError("unsupported Predictor %d" % predictor)
    return dec


def parse_xref(data, offset):
    num, gen, d, raw = read_direct_object(data, offset)
    if not re.search(rb"/Type\s*/XRef\b", d):
        raise ValueError("object at %d is not /Type/XRef" % offset)
    decoded = decode_flate_stream(d, raw)

    wm = re.search(rb"/W\s*\[\s*([0-9\s]+)\]", d)
    if not wm:
        raise ValueError("xref stream missing /W")
    W = [int(x) for x in wm.group(1).split()]
    entry_width = sum(W)
    if len(decoded) % entry_width:
        raise ValueError("xref stream data length not a multiple of entry width")

    im = re.search(rb"/Index\s*\[\s*([0-9\s]+)\]", d)
    if im:
        vals = [int(x) for x in im.group(1).split()]
        if len(vals) % 2:
            raise ValueError("odd number of values in /Index")
        index = list(zip(vals[0::2], vals[1::2]))
    else:
        sm = re.search(rb"/Size\s+(\d+)", d)
        if not sm:
            raise ValueError("xref stream missing /Size")
        index = [(0, int(sm.group(1)))]

    entries = {}
    pos = 0
    for start, count in index:
        for k in range(count):
            rec = decoded[pos:pos + entry_width]
            pos += entry_width
            fields = []
            q = 0
            for width in W:
                fields.append(int.from_bytes(rec[q:q + width], "big"))
                q += width
            typ = fields[0] if W[0] else 1
            entries[start + k] = (typ, fields[1], fields[2])

    pm = re.search(rb"/Prev\s+(\d+)", d)
    prev = int(pm.group(1)) if pm else None
    return entries, prev, d


def last_startxref(data):
    matches = list(re.finditer(rb"startxref\s+(\d+)", data))
    if not matches:
        raise ValueError("no startxref found")
    return int(matches[-1].group(1)), matches[-1]


def load_pdf_objects(data):
    """Load current objects from all xref sections, including object streams."""
    startxref, sx_match = last_startxref(data)
    chain = []
    seen = set()
    cur = startxref
    while cur is not None:
        if cur in seen:
            raise ValueError("xref /Prev cycle at %d" % cur)
        seen.add(cur)
        entries, prev, d = parse_xref(data, cur)
        chain.append((cur, entries, d))
        cur = prev

    merged = {}
    for _, entries, _ in chain:  # newest first, so keep first occurrence
        for objnum, rec in entries.items():
            if objnum not in merged:
                merged[objnum] = rec

    objects = {}
    objstms = []
    for objnum, rec in merged.items():
        typ, f2, f3 = rec
        if typ == 1:
            n, g, d, raw = read_direct_object(data, f2, expected_num=objnum)
            objects[objnum] = d
            if raw is not None and re.search(rb"/Type\s*/ObjStm\b", d):
                objstms.append((objnum, d, raw))

    for objstm_num, d, raw in objstms:
        decoded = decode_flate_stream(d, raw)
        nm = re.search(rb"/N\s+(\d+)", d)
        fm = re.search(rb"/First\s+(\d+)", d)
        if not nm or not fm:
            raise ValueError("object stream %d missing /N or /First" % objstm_num)
        N = int(nm.group(1))
        First = int(fm.group(1))
        header = decoded[:First].split()
        if len(header) < 2 * N:
            raise ValueError("object stream %d header too short" % objstm_num)
        pairs = [(int(header[2 * i]), int(header[2 * i + 1])) for i in range(N)]
        for i, (objnum, off) in enumerate(pairs):
            rec = merged.get(objnum)
            if not rec or rec[0] != 2 or rec[1] != objstm_num or rec[2] != i:
                continue  # object was overridden by a newer direct definition
            start = First + off
            end = First + (pairs[i + 1][1] if i + 1 < N else len(decoded) - First)
            objects[objnum] = decoded[start:end].strip()

    latest_dict = chain[0][2]
    # /Root and /Info normally live in the newest xref stream dictionary; follow
    # the /Prev chain into older sections if either is missing there.
    root_m = re.search(rb"/Root\s+(\d+\s+\d+\s+R)", latest_dict)
    info_m = re.search(rb"/Info\s+(\d+\s+\d+\s+R)", latest_dict)
    if root_m is None or info_m is None:
        for _, _, d in chain[1:]:
            if root_m is None:
                root_m = re.search(rb"/Root\s+(\d+\s+\d+\s+R)", d)
            if info_m is None:
                info_m = re.search(rb"/Info\s+(\d+\s+\d+\s+R)", d)
            if root_m is not None and info_m is not None:
                break
    size_m = re.search(rb"/Size\s+(\d+)", latest_dict)
    return {
        "startxref": startxref,
        "startxref_match": sx_match,
        "xref_chain": [c[0] for c in chain],
        "merged": merged,
        "objects": objects,
        "root": root_m.group(1) if root_m else None,
        "info": info_m.group(1) if info_m else None,
        "size": int(size_m.group(1)) if size_m else None,
        "latest_xref_dict": latest_dict,
    }


def entry_value(body, entries, key):
    for k, ks, ke, vs, ve in entries:
        if k == key:
            return body[vs:ve].strip()
    return None


def inspect_annotation(body):
    parsed = parse_top_level_dict(body)
    if parsed is None:
        return None
    entries, _ = parsed
    if entry_value(body, entries, b"Type") != b"/Annot":
        return None
    subtype = entry_value(body, entries, b"Subtype")
    date_entries = []
    for key, ks, ke, vs, ve in entries:
        if key in (b"CreationDate", b"M"):
            raw_val = body[vs:ve].strip()
            if raw_val.startswith(b"(D:"):
                date_entries.append((key, ks, ke, vs, ve))
    return {
        "entries": entries,
        "subtype": subtype,
        "date_entries": date_entries,
    }


def strip_date_keys(body, info):
    ranges = [(ks, ve) for _, ks, _, _, ve in info["date_entries"]]
    if not ranges:
        return body
    # Assert non-overlap.
    ordered = sorted(ranges)
    for (a1, b1), (a2, b2) in zip(ordered, ordered[1:]):
        if b1 > a2:
            raise ValueError("overlapping removal ranges in annotation")
    new_body = bytearray(body)
    for start, end in sorted(ranges, reverse=True):
        del new_body[start:end]
    return bytes(new_body)


def count_pages(objects):
    pages = []
    for num, body in objects.items():
        parsed = parse_top_level_dict(body)
        if parsed is None:
            continue
        entries, _ = parsed
        if entry_value(body, entries, b"Type") == b"/Page":
            pages.append(num)
    return pages


def catalog_numbers(objects):
    cats = []
    for num, body in objects.items():
        parsed = parse_top_level_dict(body)
        if parsed is None:
            continue
        entries, _ = parsed
        if entry_value(body, entries, b"Type") == b"/Catalog":
            cats.append(num)
    return cats


def ref_number(ref):
    if ref is None:
        return None
    m = re.fullmatch(rb"\s*(\d+)\s+\d+\s+R\s*", ref)
    return int(m.group(1)) if m else None


def catalog_body(objects, root_ref):
    root_num = ref_number(root_ref)
    if root_num is not None and root_num in objects:
        body = objects[root_num]
        parsed = parse_top_level_dict(body)
        if parsed is not None and entry_value(body, parsed[0], b"Type") == b"/Catalog":
            return root_num, body
    for num in catalog_numbers(objects):
        return num, objects[num]
    return None, None


def metadata_reference(objects, root_ref):
    _, body = catalog_body(objects, root_ref)
    if body is None:
        return None
    parsed = parse_top_level_dict(body)
    if parsed is None:
        return None
    return entry_value(body, parsed[0], b"Metadata")


def build_new_pdf(original, parsed_orig):
    objects = parsed_orig["objects"]
    merged = parsed_orig["merged"]
    startxref = parsed_orig["startxref"]
    if parsed_orig["root"] is None:
        raise ValueError("no /Root reference found in xref sections")

    changed = {}
    source_info = {}
    removed_counts = Counter()
    subtypes = Counter()
    for num, body in sorted(objects.items()):
        info = inspect_annotation(body)
        if not info:
            continue
        if not info["date_entries"]:
            continue
        subtypes[info["subtype"].decode("latin-1") if info["subtype"] else "None"] += 1
        new_body = strip_date_keys(body, info)
        # Validate key/value preservation.
        before_entries = info["entries"]
        removed_keys = [k for k, *_ in info["date_entries"]]
        after_parsed = parse_top_level_dict(new_body)
        if after_parsed is None:
            raise ValueError("annotation %d no longer parses as dict" % num)
        after_entries, _ = after_parsed
        expected_keys = list(k for k, *_ in before_entries if k not in (b"CreationDate", b"M"))
        actual_keys = [k for k, *_ in after_entries]
        if actual_keys != expected_keys:
            raise ValueError("key list changed unexpectedly for annotation %d" % num)
        # Compare all remaining values byte-for-byte.
        before_by_pos = [(k, body[vs:ve]) for k, _, _, vs, ve in before_entries
                         if k not in (b"CreationDate", b"M")]
        after_by_pos = [(k, new_body[vs:ve]) for k, _, _, vs, ve in after_entries]
        if before_by_pos != after_by_pos:
            raise ValueError("non-date values changed for annotation %d" % num)
        # Ensure no target date keys remain at top level.
        after_info = inspect_annotation(new_body)
        if after_info is None or after_info["date_entries"]:
            raise ValueError("date keys remain in annotation %d" % num)
        if b"/CreationDate" in new_body or re.search(rb"/M\s*\(\s*D:", new_body):
            raise ValueError("raw date key remains in annotation %d" % num)
        # Contents text must be identical.
        before_contents = entry_value(body, info["entries"], b"Contents")
        after_contents = entry_value(new_body, after_info["entries"], b"Contents")
        if before_contents != after_contents:
            raise ValueError("Contents changed for annotation %d" % num)
        if after_contents is None:
            raise ValueError("annotation %d has no Contents" % num)

        changed[num] = new_body
        source_info[num] = {
            "subtype": info["subtype"],
            "contents": after_contents,
            "body_before": body,
            "body_after": new_body,
        }
        for key in removed_keys:
            removed_counts[key.decode("ascii")] += 1

    if not changed:
        raise SystemExit(
            "no annotation objects with /CreationDate or /M date keys found; "
            "nothing to strip; output not written"
        )

    new_xref_num = max(merged) + 1
    new_size = new_xref_num + 1

    out = bytearray(original)
    offsets = {}
    for num in sorted(changed):
        out.extend(b"\n")
        offsets[num] = len(out)
        out.extend(("%d 0 obj\n" % num).encode("ascii"))
        out.extend(changed[num])
        out.extend(b"\nendobj\n")

    xref_offset = len(out)
    offsets[new_xref_num] = xref_offset

    all_nums = sorted(changed) + [new_xref_num]
    index_parts = []
    for num in all_nums:
        index_parts.extend([str(num), "1"])
    index_str = " ".join(index_parts)

    xref_data = bytearray()
    for num in all_nums:
        off = offsets[num]
        if off >= 2 ** 32:
            raise ValueError("offset too large for 4-byte field")
        xref_data.extend(b"\x01")
        xref_data.extend(off.to_bytes(4, "big"))
        xref_data.extend((0).to_bytes(2, "big"))
    compressed = zlib.compress(bytes(xref_data), 9)

    root_num = parsed_orig["root"].decode("ascii")
    info_num = parsed_orig["info"].decode("ascii") if parsed_orig["info"] else None
    trailer = "/Root %s" % root_num
    if info_num is not None:
        trailer += "/Info %s" % info_num
    xref_dict = (
        "<</Type/XRef/Size %d/W[1 4 2]/Index[%s]%s"
        "/Prev %d/Filter/FlateDecode/Length %d>>"
        % (new_size, index_str, trailer, startxref, len(compressed))
    ).encode("ascii")

    out.extend(("%d 0 obj\n" % new_xref_num).encode("ascii"))
    out.extend(xref_dict)
    out.extend(b"stream\n")
    out.extend(compressed)
    out.extend(b"\nendstream\nendobj\n")
    out.extend(b"\nstartxref\n")
    out.extend(str(xref_offset).encode("ascii"))
    out.extend(b"\n%%EOF\n")

    return bytes(out), changed, source_info, {
        "new_xref_num": new_xref_num,
        "new_size": new_size,
        "xref_offset": xref_offset,
        "offsets": offsets,
        "all_nums": all_nums,
        "xref_data_raw_len": len(xref_data),
        "xref_stream_len": len(compressed),
        "removed_counts": dict(removed_counts),
        "subtypes": dict(subtypes),
        "root": root_num,
        "info": info_num,
        "prev": startxref,
    }


def verify_new(original, new, parsed_orig, changed, source_info, meta):
    report = {}
    report["prefix_exact"] = new.startswith(original)
    if not report["prefix_exact"]:
        raise ValueError("original is not a strict prefix of new file")

    parsed_new = load_pdf_objects(new)
    # Every appended direct object must be present by offset and parse cleanly.
    report["new_startxref"] = parsed_new["startxref"]
    if parsed_new["startxref"] != meta["xref_offset"]:
        raise ValueError("new startxref mismatch")

    # Decode the appended xref stream directly.
    entries, prev, xd = parse_xref(new, meta["xref_offset"])
    report["new_xref_entries"] = len(entries)
    report["new_xref_prev"] = prev
    if prev != meta["prev"]:
        raise ValueError("new xref /Prev mismatch")
    if set(entries) != set(meta["all_nums"]):
        raise ValueError("new xref /Index object set mismatch")
    if len(entries) != len(changed) + 1:
        raise ValueError("unexpected new xref entry count")

    offsets_ok = True
    for num in meta["all_nums"]:
        typ, off, gen = entries[num]
        if typ != 1 or gen != 0:
            raise ValueError("bad xref entry for object %d: %r" % (num, (typ, off, gen)))
        prefix = ("%d 0 obj" % num).encode("ascii")
        if new[off:off + len(prefix)] != prefix:
            raise ValueError("xref offset for object %d does not point at header" % num)
    report["xref_offsets_ok"] = offsets_ok
    xref_header = ("%d 0 obj" % meta["new_xref_num"]).encode("ascii")
    report["xref_header_ok"] = (
        new[meta["xref_offset"]:meta["xref_offset"] + len(xref_header)] == xref_header
    )
    if not report["xref_header_ok"]:
        raise ValueError("new xref object header mismatch")
    report["xref_data_raw_len"] = meta["xref_data_raw_len"]
    report["xref_stream_len"] = meta["xref_stream_len"]

    # Re-parse the appended annotation objects from the new bytes.
    contents_preserved = 0
    no_date_keys = 0
    annot_count = 0
    for num in sorted(changed):
        off = meta["offsets"][num]
        _, _, body, raw = read_direct_object(new, off, expected_num=num)
        if raw is not None:
            raise ValueError("appended annotation %d unexpectedly has a stream" % num)
        annot_count += 1
        info = inspect_annotation(body)
        if info is None:
            raise ValueError("appended object %d is not an annotation" % num)
        if info["date_entries"]:
            raise ValueError("appended object %d still has date entries" % num)
        if b"/CreationDate" in body or re.search(rb"/M\s*\(\s*D:", body):
            raise ValueError("appended object %d still contains raw date key" % num)
        no_date_keys += 1
        contents = entry_value(body, info["entries"], b"Contents")
        if contents != source_info[num]["contents"]:
            raise ValueError("appended object %d lost/changed Contents" % num)
        contents_preserved += 1
    report["annotations_reparsed"] = annot_count
    report["contents_preserved"] = contents_preserved
    report["annotations_without_date_keys"] = no_date_keys

    # Full-file structural checks.
    pages_orig = count_pages(parsed_orig["objects"])
    pages_new = count_pages(parsed_new["objects"])
    report["page_count_original"] = len(pages_orig)
    report["page_count_new"] = len(pages_new)
    if len(pages_orig) != len(pages_new):
        raise ValueError("page count changed: %d -> %d" % (len(pages_orig), len(pages_new)))

    cats_orig = sorted(catalog_numbers(parsed_orig["objects"]))
    cats_new = sorted(catalog_numbers(parsed_new["objects"]))
    report["catalog_objects_original"] = cats_orig
    report["catalog_objects_new"] = cats_new
    if cats_orig != cats_new:
        raise ValueError("catalog object set changed")
    report["catalog_objects_unchanged"] = all(
        parsed_orig["objects"].get(num) == parsed_new["objects"].get(num)
        for num in cats_orig
    )
    if not report["catalog_objects_unchanged"]:
        raise ValueError("catalog object bytes changed")

    report["root_reference"] = parsed_orig["root"].decode("ascii")
    report["info_reference"] = (
        parsed_orig["info"].decode("ascii") if parsed_orig["info"] else None
    )
    report["root_unchanged"] = parsed_orig["root"] == parsed_new["root"]
    report["info_unchanged"] = parsed_orig["info"] == parsed_new["info"]

    root_num = ref_number(parsed_orig["root"])
    info_num = ref_number(parsed_orig["info"])
    report["root_object_unchanged"] = (
        parsed_orig["objects"].get(root_num) == parsed_new["objects"].get(root_num)
    )
    report["info_object_unchanged"] = (
        parsed_orig["objects"].get(info_num) == parsed_new["objects"].get(info_num)
    )

    meta_ref_orig = metadata_reference(parsed_orig["objects"], parsed_orig["root"])
    meta_ref_new = metadata_reference(parsed_new["objects"], parsed_new["root"])
    meta_num_orig = ref_number(meta_ref_orig)
    meta_num_new = ref_number(meta_ref_new)
    report["metadata_reference"] = (
        meta_ref_orig.decode("ascii") if meta_ref_orig else None
    )
    report["metadata_reference_unchanged"] = meta_ref_orig == meta_ref_new
    report["metadata_object_unchanged"] = (
        parsed_orig["objects"].get(meta_num_orig)
        == parsed_new["objects"].get(meta_num_new)
    )

    if not (report["root_unchanged"] and report["info_unchanged"]
            and report["root_object_unchanged"]
            and report["info_object_unchanged"]
            and report["metadata_reference_unchanged"]
            and report["metadata_object_unchanged"]):
        raise ValueError("/Root, /Info, or /Metadata object changed")
    return report


def main():
    ap = argparse.ArgumentParser(
        description="Strip /CreationDate and /M date keys from PDF annotation "
                    "objects via an append-only incremental update."
    )
    ap.add_argument("input", help="input PDF path (read-only, never modified)")
    ap.add_argument("output", help="output PDF path (must not already exist)")
    ap.add_argument("--dry-run", action="store_true",
                    help="parse, build in memory, and verify; write no output file")
    args = ap.parse_args()

    with open(args.input, "rb") as fh:
        original = fh.read()
    orig_size_before = len(original)
    orig_sha_before = sha256(original)

    parsed_orig = load_pdf_objects(original)
    new, changed, source_info, meta = build_new_pdf(original, parsed_orig)
    verify = verify_new(original, new, parsed_orig, changed, source_info, meta)

    with open(args.input, "rb") as fh:
        original_after = fh.read()
    orig_untouched = (
        len(original_after) == orig_size_before
        and sha256(original_after) == orig_sha_before
        and original_after == original
    )
    if not orig_untouched:
        raise ValueError("input file changed during processing")

    written = False
    if not args.dry_run:
        try:
            with open(args.output, "xb") as fh:
                fh.write(new)
        except FileExistsError:
            raise SystemExit("refusing to overwrite existing output: %s" % args.output)
        written = True
        with open(args.output, "rb") as fh:
            out_read = fh.read()
        if out_read != new:
            raise ValueError("written output differs from in-memory new bytes")
        out_size = len(out_read)
        out_sha = sha256(out_read)
        if out_size != len(new):
            raise ValueError("written output size mismatch")
    else:
        out_size = len(new)
        out_sha = sha256(new)

    report = {
        "status": "ok" if written else "dry_run_ok",
        "original": {
            "path": args.input,
            "size_before": orig_size_before,
            "sha256_before": orig_sha_before,
            "size_after": len(original_after),
            "sha256_after": sha256(original_after),
            "byte_identical_after": orig_untouched,
        },
        "output": {
            "path": args.output,
            "written": written,
            "size": out_size,
            "sha256": out_sha,
        },
        "changed_annotation_objects": len(changed),
        "changed_object_numbers": sorted(changed),
        "removed_keys": meta["removed_counts"],
        "subtypes": meta["subtypes"],
        "new_xref_object": meta["new_xref_num"],
        "new_size": meta["new_size"],
        "new_xref_offset": meta["xref_offset"],
        "new_xref_prev": meta["prev"],
        "root": meta["root"],
        "info": meta["info"],
        "verification": verify,
    }
    print(json.dumps(report, indent=2, sort_keys=False))


if __name__ == "__main__":
    main()
