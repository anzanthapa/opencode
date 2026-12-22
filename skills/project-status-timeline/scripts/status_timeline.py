#!/usr/bin/env python3
"""Validate, show, and render a single-file project status timeline.

Reads ``docs/status_timeline.json`` (or a supplied path). Standard library only.
Read-only except ``render-html`` when writing an output file.
"""

from __future__ import annotations

import argparse
import html
import json
import sys
import textwrap
from pathlib import Path
from typing import Any, Mapping

try:
    import curses
except ImportError:  # pragma: no cover
    curses = None  # type: ignore[assignment]


SCHEMA_VERSION = 1
DEFAULT_PATH = "docs/status_timeline.json"
STATUSES = ("done", "review", "blocked", "next", "pending", "deferred", "future")
STATUS_LABELS = {
    "done": "DONE",
    "review": "IN REVIEW",
    "blocked": "BLOCKED",
    "next": "NEXT",
    "pending": "PENDING",
    "deferred": "DEFERRED",
    "future": "FUTURE",
}
NARROW_WIDTH = 86
MIN_WIDTH = 30
MIN_HEIGHT = 10


class TimelineDataError(ValueError):
    """Raised when the status timeline document is missing or invalid."""


def _require_text(value: Any, location: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise TimelineDataError(f"{location} must be a non-empty string")
    return value


def _require_mapping(value: Any, location: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise TimelineDataError(f"{location} must be a JSON object")
    return value


def validate_timeline(data: Any) -> dict[str, Any]:
    """Validate and return a loaded timeline document, failing closed."""
    root = _require_mapping(data, "timeline")
    if root.get("schema_version") != SCHEMA_VERSION:
        raise TimelineDataError(
            f"timeline.schema_version must be {SCHEMA_VERSION}")
    for field in ("title", "snapshot_date", "current_phase_id",
                  "current_focus", "honest_status"):
        _require_text(root.get(field), f"timeline.{field}")
    for optional in ("project", "goal"):
        if optional in root and root[optional] is not None:
            _require_text(root[optional], f"timeline.{optional}")
    tracks = root.get("tracks")
    if tracks is not None:
        tracks = _require_mapping(tracks, "timeline.tracks")
        for key, value in tracks.items():
            _require_text(key, "timeline.tracks key")
            _require_text(value, f"timeline.tracks.{key}")

    kpis = root.get("kpis")
    if not isinstance(kpis, list) or not kpis:
        raise TimelineDataError("timeline.kpis must be a non-empty list")
    for index, raw_kpi in enumerate(kpis):
        location = f"timeline.kpis[{index}]"
        kpi = _require_mapping(raw_kpi, location)
        _require_text(kpi.get("value"), f"{location}.value")
        _require_text(kpi.get("label"), f"{location}.label")

    phases = root.get("phases")
    if not isinstance(phases, list) or not phases:
        raise TimelineDataError("timeline.phases must be a non-empty list")
    phase_ids: set[str] = set()
    checkpoint_ids: set[str] = set()
    for phase_index, raw_phase in enumerate(phases):
        location = f"timeline.phases[{phase_index}]"
        phase = _require_mapping(raw_phase, location)
        phase_id = _require_text(phase.get("id"), f"{location}.id")
        if phase_id in phase_ids:
            raise TimelineDataError(f"duplicate phase id: {phase_id}")
        phase_ids.add(phase_id)
        number = phase.get("number")
        if isinstance(number, bool) or not isinstance(number, int) or number < 0:
            raise TimelineDataError(
                f"{location}.number must be a nonnegative integer")
        for field in ("title", "summary"):
            _require_text(phase.get(field), f"{location}.{field}")
        if phase.get("status") not in STATUSES:
            raise TimelineDataError(
                f"{location}.status must be one of {', '.join(STATUSES)}")
        checkpoints = phase.get("checkpoints")
        if not isinstance(checkpoints, list):
            raise TimelineDataError(f"{location}.checkpoints must be a list")
        for checkpoint_index, raw_checkpoint in enumerate(checkpoints):
            point_location = f"{location}.checkpoints[{checkpoint_index}]"
            checkpoint = _require_mapping(raw_checkpoint, point_location)
            checkpoint_id = _require_text(
                checkpoint.get("id"), f"{point_location}.id")
            if checkpoint_id in checkpoint_ids:
                raise TimelineDataError(
                    f"duplicate checkpoint id: {checkpoint_id}")
            checkpoint_ids.add(checkpoint_id)
            track = checkpoint.get("track", "general")
            _require_text(track, f"{point_location}.track")
            if checkpoint.get("status") not in STATUSES:
                raise TimelineDataError(
                    f"{point_location}.status must be one of {', '.join(STATUSES)}")
            for field in ("date", "title", "summary"):
                _require_text(checkpoint.get(field), f"{point_location}.{field}")
            details = checkpoint.get("details", [])
            if not isinstance(details, list):
                raise TimelineDataError(
                    f"{point_location}.details must be a list")
            for detail_index, detail in enumerate(details):
                _require_text(
                    detail, f"{point_location}.details[{detail_index}]")

    if root["current_phase_id"] not in phase_ids:
        raise TimelineDataError(
            "timeline.current_phase_id does not match a phase id")
    return dict(root)


def load_timeline(path: str | Path | None = None) -> dict[str, Any]:
    timeline_path = Path(path) if path is not None else Path(DEFAULT_PATH)
    try:
        text = timeline_path.read_text(encoding="utf-8")
    except OSError as error:
        raise TimelineDataError(
            f"cannot read status timeline {timeline_path}: {error}") from error
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise TimelineDataError(
            f"invalid JSON in status timeline {timeline_path}: {error}") from error
    return validate_timeline(data)


def status_label(status: str) -> str:
    if status not in STATUS_LABELS:
        raise ValueError(f"unknown status: {status}")
    return STATUS_LABELS[status]


def track_map(timeline: Mapping[str, Any]) -> dict[str, str]:
    tracks = timeline.get("tracks")
    result: dict[str, str] = {}
    if isinstance(tracks, Mapping):
        for key, value in tracks.items():
            result[str(key)] = str(value)
    for phase in timeline["phases"]:
        for checkpoint in phase.get("checkpoints", []):
            track_id = checkpoint.get("track", "general")
            if track_id not in result:
                result[track_id] = track_id
    if not result:
        result["general"] = "General"
    return result


def cp_track(checkpoint: Mapping[str, Any]) -> str:
    return checkpoint.get("track", "general")


def current_phase(timeline: Mapping[str, Any]) -> Mapping[str, Any]:
    for phase in timeline["phases"]:
        if phase["id"] == timeline["current_phase_id"]:
            return phase
    raise ValueError(f"unknown phase id: {timeline['current_phase_id']}")


def checkpoint_counts(timeline: Mapping[str, Any]) -> dict[str, int]:
    counts = {status: 0 for status in STATUSES}
    for phase in timeline["phases"]:
        for checkpoint in phase.get("checkpoints", []):
            counts[checkpoint["status"]] += 1
    counts["all"] = sum(counts[status] for status in STATUSES)
    return counts


def visible_checkpoints(timeline: Mapping[str, Any], track: str = "all",
                        status: str = "all") -> list[tuple[dict[str, Any], dict[str, Any]]]:
    tracks = ["all"] + list(track_map(timeline))
    if track not in tracks:
        raise ValueError(f"track must be one of {', '.join(tracks)}")
    if status not in ("all",) + STATUSES:
        raise ValueError(
            f"status must be one of {', '.join(('all',) + STATUSES)}")
    result: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for phase in timeline["phases"]:
        for checkpoint in phase.get("checkpoints", []):
            if track != "all" and cp_track(checkpoint) != track:
                continue
            if status != "all" and checkpoint["status"] != status:
                continue
            result.append((phase, checkpoint))
    return result


def wrap_text(text: str, width: int, initial_indent: str = "",
              subsequent_indent: str = "") -> list[str]:
    if width < 4:
        width = 4
    if not text:
        return [initial_indent.rstrip()]
    lines = textwrap.wrap(
        text, width=width, initial_indent=initial_indent,
        subsequent_indent=subsequent_indent, break_long_words=True,
        break_on_hyphens=False, replace_whitespace=True, drop_whitespace=True)
    return lines or [initial_indent.rstrip()]


def fit_text(text: str, width: int) -> str:
    if len(text) <= width:
        return text
    if width <= 3:
        return text[:width]
    return text[:width - 3] + "..."


def format_plain_snapshot(timeline: Mapping[str, Any], width: int = 100) -> str:
    width = max(40, width)
    tracks = track_map(timeline)
    current = current_phase(timeline)
    lines = [
        timeline["title"],
        "=" * min(width, len(timeline["title"]) + 10),
        f"Snapshot date: {timeline['snapshot_date']}",
        f"Current phase: PHASE {current['number']} - {current['title']} "
        f"[{status_label(current['status'])}] <<< NOW",
        "",
    ]
    lines.extend(wrap_text(f"Current focus: {timeline['current_focus']}", width))
    lines.append("")
    lines.extend(wrap_text(f"Honest status: {timeline['honest_status']}", width))
    lines.extend(["", "Key status:"])
    for kpi in timeline["kpis"]:
        lines.extend(wrap_text(f"  - {kpi['value']}: {kpi['label']}", width))
    counts = checkpoint_counts(timeline)
    lines.append("  - Checkpoints by status: " + ", ".join(
        f"{status_label(status)}={counts[status]}" for status in STATUSES
    ) + f", TOTAL={counts['all']}")
    lines.append("")
    lines.append("-" * width)
    for phase in timeline["phases"]:
        marker = " <<< NOW" if phase["id"] == timeline["current_phase_id"] else ""
        heading = (
            f"PHASE {phase['number']} [{status_label(phase['status'])}] "
            f"{phase['title']}{marker}"
        )
        lines.append("")
        lines.extend(wrap_text(heading, width))
        lines.extend(wrap_text(phase["summary"], width, initial_indent="  ",
                               subsequent_indent="  "))
        for checkpoint in phase.get("checkpoints", []):
            lines.append("")
            item = (
                f"  [{status_label(checkpoint['status'])}] {checkpoint['date']} | "
                f"{tracks.get(cp_track(checkpoint), cp_track(checkpoint))} | "
                f"{checkpoint['title']}"
            )
            lines.extend(wrap_text(item, width))
            lines.extend(wrap_text(checkpoint["summary"], width,
                                   initial_indent="      ", subsequent_indent="      "))
            for detail in checkpoint.get("details", []):
                lines.extend(wrap_text(f"- {detail}", width,
                                       initial_indent="      ", subsequent_indent="        "))
    return "\n".join(lines).rstrip() + "\n"


def _init_colors() -> dict[str, int]:
    pairs: dict[str, int] = {}
    if curses is None or not curses.has_colors():
        return pairs
    try:
        curses.start_color()
        try:
            curses.use_default_colors()
        except curses.error:
            pass
        specs = (
            ("done", curses.COLOR_GREEN), ("review", curses.COLOR_YELLOW),
            ("blocked", curses.COLOR_RED), ("next", curses.COLOR_CYAN),
            ("pending", curses.COLOR_WHITE), ("deferred", curses.COLOR_MAGENTA),
            ("future", curses.COLOR_BLUE),
        )
        for index, (status, foreground) in enumerate(specs, start=1):
            curses.init_pair(index, foreground, -1)
            pairs[status] = curses.color_pair(index)
    except curses.error:
        return {}
    return pairs


def _draw(stdscr: Any, y: int, x: int, text: str, width: int,
          attr: int = 0, fill: bool = False) -> None:
    if curses is None or y < 0 or x < 0 or width <= 0:
        return
    try:
        height, screen_width = stdscr.getmaxyx()
    except curses.error:
        return
    if y >= height or x >= screen_width:
        return
    max_length = min(width, screen_width - x)
    if max_length <= 0:
        return
    value = text.ljust(width) if fill else text
    try:
        stdscr.addnstr(y, x, value, max_length, attr)
    except curses.error:
        pass


def _checkpoint_line(phase: Mapping[str, Any], checkpoint: Mapping[str, Any],
                     tracks: Mapping[str, str], width: int, selected: bool) -> str:
    marker = "> " if selected else "  "
    tag = f"[{status_label(checkpoint['status'])}]"
    track = tracks.get(cp_track(checkpoint), cp_track(checkpoint))
    return fit_text(
        f"{marker}{tag} P{phase['number']} {track} {checkpoint['title']}", width)


def _detail_lines(timeline: Mapping[str, Any], phase: Mapping[str, Any],
                  checkpoint: Mapping[str, Any], width: int,
                  expanded: bool) -> list[str]:
    tracks = track_map(timeline)
    track = tracks.get(cp_track(checkpoint), cp_track(checkpoint))
    lines: list[str] = []
    lines.extend(wrap_text(
        f"PHASE {phase['number']} — {phase['title']} | {track} | "
        f"[{status_label(checkpoint['status'])}] | {checkpoint['date']}", width))
    lines.append("")
    lines.extend(wrap_text(checkpoint["title"], width))
    lines.append("")
    lines.extend(wrap_text(checkpoint["summary"], width))
    lines.append("")
    if expanded:
        lines.append("EVIDENCE / DETAILS")
        details = checkpoint.get("details", [])
        if details:
            for detail in details:
                lines.extend(wrap_text(f"- {detail}", width, subsequent_indent="  "))
        else:
            lines.append("(no details recorded)")
    else:
        lines.append("Press Enter/Space to show evidence and details.")
    return lines


def _draw_header(stdscr: Any, timeline: Mapping[str, Any], width: int,
                 track: str, status: str, shown: int, total: int,
                 colors: Mapping[str, int]) -> None:
    title = f"{timeline['title']} | Snapshot {timeline['snapshot_date']}"
    _draw(stdscr, 0, 0, fit_text(title, width), width,
          curses.A_BOLD | curses.A_UNDERLINE)
    phase = current_phase(timeline)
    _draw(stdscr, 1, 0, fit_text(
        f"CURRENT: PHASE {phase['number']} - {phase['title']} "
        f"[{status_label(phase['status'])}] | {timeline['honest_status']}",
        width), width, colors.get("review", 0) | curses.A_BOLD)
    tracks = track_map(timeline)
    track_text = "ALL" if track == "all" else tracks.get(track, track)
    status_text = "ALL" if status == "all" else status_label(status)
    _draw(stdscr, 2, 0, fit_text(
        f"Track filter (t): {track_text} | Status filter (s): {status_text} | "
        f"Showing {shown}/{total} checkpoints | r reset filters", width),
        width, curses.A_DIM)
    _draw(stdscr, 3, 0, "-" * width, width, curses.A_DIM)


def _draw_list(stdscr: Any, timeline: Mapping[str, Any],
               items: list[tuple[dict[str, Any], dict[str, Any]]],
               state: dict[str, Any], top: int, height: int, width: int,
               colors: Mapping[str, int]) -> None:
    tracks = track_map(timeline)
    if not items:
        for row, line in enumerate(wrap_text(
                "No checkpoints match these filters. Press r to reset filters.",
                max(4, width))):
            if row < height:
                _draw(stdscr, top + row, 0, line, width, curses.A_BOLD)
        return
    selected = min(state["selected"], len(items) - 1)
    state["selected"] = selected
    start = 0
    if len(items) > height:
        start = max(0, min(selected - height // 2, len(items) - height))
    for row, index in enumerate(range(start, min(len(items), start + height))):
        phase, checkpoint = items[index]
        line = _checkpoint_line(phase, checkpoint, tracks, width, index == selected)
        attr = (curses.A_REVERSE | curses.A_BOLD) if index == selected \
            else colors.get(checkpoint["status"], 0)
        _draw(stdscr, top + row, 0, line, width, attr, fill=True)


def _draw_detail(stdscr: Any, timeline: Mapping[str, Any],
                 items: list[tuple[dict[str, Any], dict[str, Any]]],
                 state: dict[str, Any], top: int, height: int, x: int,
                 width: int, colors: Mapping[str, int], expanded: bool) -> None:
    if not items:
        _draw(stdscr, top, x, fit_text("No checkpoint selected.", width),
              width, curses.A_DIM)
        return
    phase, checkpoint = items[min(state["selected"], len(items) - 1)]
    lines = _detail_lines(timeline, phase, checkpoint, max(4, width), expanded)
    max_scroll = max(0, len(lines) - height)
    scroll = max(0, min(state["detail_scroll"], max_scroll))
    state["detail_scroll"] = scroll
    for row, line in enumerate(lines[scroll:scroll + height]):
        attr = 0
        if row == 0:
            attr = colors.get(checkpoint["status"], 0) | curses.A_BOLD
        _draw(stdscr, top + row, x, fit_text(line, width), width, attr)


def _draw_footer(stdscr: Any, height: int, width: int, narrow: bool,
                 narrow_detail: bool, line_count: int, scroll: int,
                 body_height: int) -> None:
    if narrow and narrow_detail:
        keys = ("Enter/Backspace back | PgUp/PgDn scroll | t track | s status | "
                "r reset | R refresh | p plain | q quit")
    else:
        keys = ("j/k/arrows move | Enter/Space details | PgUp/PgDn scroll | "
                "t track | s status | r reset | R refresh | p plain | q quit")
    if line_count > body_height:
        first = min(line_count, scroll + 1)
        last = min(line_count, scroll + body_height)
        keys = f"[lines {first}-{last}/{line_count}] " + keys
    _draw(stdscr, height - 1, 0, fit_text(keys, width), width, curses.A_DIM)


def _draw_screen(stdscr: Any, timeline: Mapping[str, Any],
                 items: list[tuple[dict[str, Any], dict[str, Any]]],
                 state: dict[str, Any], track: str, status: str,
                 colors: Mapping[str, int]) -> None:
    stdscr.erase()
    try:
        height, width = stdscr.getmaxyx()
    except curses.error:
        return
    if height < MIN_HEIGHT or width < MIN_WIDTH:
        _draw(stdscr, 0, 0, fit_text(
            "Terminal too small for the timeline viewer. Enlarge it or press q.",
            max(1, width)), max(1, width), curses.A_BOLD)
        stdscr.refresh()
        return
    counts = checkpoint_counts(timeline)
    _draw_header(stdscr, timeline, width, track, status, len(items),
                 counts["all"], colors)
    status_message = state.get("status_message", "")
    top = 4
    if status_message:
        attr = (colors.get("blocked", 0) if state.get("status_is_error")
                else colors.get("done", 0)) | curses.A_BOLD
        _draw(stdscr, 3, 0, fit_text(status_message, width), width, attr)
        _draw(stdscr, 4, 0, "-" * width, width, curses.A_DIM)
        top = 5
    body_height = max(1, height - top - 1)
    narrow = width < NARROW_WIDTH
    if narrow:
        if state["narrow_detail"] and items:
            _draw_detail(stdscr, timeline, items, state, top, body_height, 0,
                         width, colors, expanded=True)
        else:
            if state["narrow_detail"] and not items:
                state["narrow_detail"] = False
            _draw_list(stdscr, timeline, items, state, top, body_height,
                       width, colors)
    else:
        left_width = max(28, min(width // 2, width - 30))
        right_x = left_width + 1
        right_width = width - right_x
        for row in range(top, top + body_height):
            _draw(stdscr, row, left_width, "|", 1, curses.A_DIM)
        _draw_list(stdscr, timeline, items, state, top, body_height,
                   left_width - 1, colors)
        _draw_detail(stdscr, timeline, items, state, top, body_height,
                     right_x, right_width, colors, state["expanded"])
    line_count = 0
    scroll = state["detail_scroll"]
    if items and (not narrow or state["narrow_detail"]):
        phase, checkpoint = items[min(state["selected"], len(items) - 1)]
        detail_width = width if narrow else width - (
            max(28, min(width // 2, width - 30)) + 1)
        line_count = len(_detail_lines(
            timeline, phase, checkpoint, max(4, detail_width),
            expanded=state["expanded"] if not narrow else True))
    _draw_footer(stdscr, height, width, narrow, state["narrow_detail"],
                 line_count, scroll, body_height)
    stdscr.refresh()


def _interactive_loop(stdscr: Any, timeline: Mapping[str, Any],
                      initial_track: str, initial_status: str,
                      timeline_path: Path) -> tuple[str, Mapping[str, Any]]:
    if curses is None:
        raise RuntimeError("python curses module is unavailable")
    try:
        curses.curs_set(0)
    except curses.error:
        pass
    stdscr.keypad(True)
    colors = _init_colors()
    track_options = ["all"] + list(track_map(timeline))
    status_options = ["all"] + list(STATUSES)
    track_index = track_options.index(initial_track)
    status_index = status_options.index(initial_status)
    state: dict[str, Any] = {
        "selected": 0, "detail_scroll": 0, "expanded": False,
        "narrow_detail": False, "status_message": "", "status_is_error": False,
    }

    def refresh_items() -> list[tuple[dict[str, Any], dict[str, Any]]]:
        return visible_checkpoints(
            timeline, track_options[track_index], status_options[status_index])

    items = refresh_items()
    while True:
        _draw_screen(stdscr, timeline, items, state,
                     track_options[track_index], status_options[status_index],
                     colors)
        key = stdscr.getch()
        if key == -1:
            continue
        try:
            _, width = stdscr.getmaxyx()
        except curses.error:
            width = 80
        narrow = width < NARROW_WIDTH
        if key in (ord("q"), ord("Q")):
            return "quit", timeline
        if key in (ord("p"), ord("P")):
            return "plain", timeline
        if key in (ord("t"), ord("T")):
            track_index = (track_index + 1) % len(track_options)
            state.update(selected=0, detail_scroll=0, narrow_detail=False)
            items = refresh_items()
        elif key in (ord("s"), ord("S")):
            status_index = (status_index + 1) % len(status_options)
            state.update(selected=0, detail_scroll=0, narrow_detail=False)
            items = refresh_items()
        elif key in (ord("r"), ord("R")):
            if key == ord("R"):
                try:
                    new_timeline = load_timeline(timeline_path)
                except TimelineDataError as error:
                    state["status_message"] = (
                        f"Reload failed - keeping current view: {error}")
                    state["status_is_error"] = True
                else:
                    previous_id = None
                    if items:
                        previous_id = items[min(
                            state["selected"], len(items) - 1)][1].get("id")
                    timeline = new_timeline
                    track_options = ["all"] + list(track_map(timeline))
                    if track_options[track_index] not in track_options:
                        track_index = 0
                    items = refresh_items()
                    selected = 0
                    if previous_id is not None:
                        for idx, (_phase, cp) in enumerate(items):
                            if cp.get("id") == previous_id:
                                selected = idx
                                break
                        else:
                            selected = min(state["selected"], max(0, len(items) - 1))
                    state["selected"] = selected
                    state["status_message"] = (
                        f"Timeline reloaded - snapshot {timeline['snapshot_date']}")
                    state["status_is_error"] = False
                    state["detail_scroll"] = 0
                    state["narrow_detail"] = False
            else:
                track_index = 0
                status_index = 0
                state.update(selected=0, detail_scroll=0, expanded=False,
                             narrow_detail=False, status_message="",
                             status_is_error=False)
                items = refresh_items()
        elif key in (curses.KEY_UP, ord("k"), ord("K")):
            if items:
                state["selected"] = max(0, state["selected"] - 1)
                state["detail_scroll"] = 0
        elif key in (curses.KEY_DOWN, ord("j"), ord("J")):
            if items:
                state["selected"] = min(len(items) - 1, state["selected"] + 1)
                state["detail_scroll"] = 0
        elif key in (curses.KEY_HOME, ord("g")):
            state["selected"] = 0
            state["detail_scroll"] = 0
        elif key in (curses.KEY_END, ord("G")):
            if items:
                state["selected"] = len(items) - 1
                state["detail_scroll"] = 0
        elif key in (10, 13, curses.KEY_ENTER, ord(" ")):
            if narrow:
                if items:
                    state["narrow_detail"] = not state["narrow_detail"]
                    state["detail_scroll"] = 0
            else:
                state["expanded"] = not state["expanded"]
                state["detail_scroll"] = 0
        elif key == curses.KEY_PPAGE:
            step = 1
            try:
                step = max(1, (stdscr.getmaxyx()[0] - 6) // 2)
            except curses.error:
                pass
            state["detail_scroll"] = max(0, state["detail_scroll"] - step)
        elif key == curses.KEY_NPAGE:
            step = 1
            try:
                step = max(1, (stdscr.getmaxyx()[0] - 6) // 2)
            except curses.error:
                pass
            state["detail_scroll"] += step
        elif key in (curses.KEY_BACKSPACE, 127, 27, curses.KEY_LEFT):
            if narrow and state["narrow_detail"]:
                state["narrow_detail"] = False
                state["detail_scroll"] = 0


def run_interactive(timeline: Mapping[str, Any], *, track: str = "all",
                    status: str = "all",
                    timeline_path: Path) -> tuple[str, Mapping[str, Any]]:
    if curses is None:
        raise RuntimeError("python curses module is unavailable")
    result = curses.wrapper(
        _interactive_loop, timeline, track, status, timeline_path)
    return result[0], result[1]


def render_html(timeline: Mapping[str, Any], output: str,
                template_path: Path) -> None:
    template = template_path.read_text(encoding="utf-8")
    data_json = json.dumps(timeline, ensure_ascii=True).replace("</", "<\\/")
    page_title = html.escape(str(timeline["title"]))
    document = template.replace("__PAGE_TITLE__", page_title)
    document = document.replace("__TIMELINE_JSON__", data_json)
    if output == "-":
        sys.stdout.write(document)
    else:
        out_path = Path(output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(document, encoding="utf-8")
        print(f"Wrote {out_path}")


def cmd_validate(args: argparse.Namespace) -> int:
    try:
        timeline = load_timeline(args.path)
    except TimelineDataError as error:
        print(f"Status timeline error: {error}", file=sys.stderr)
        return 2
    checkpoints = sum(len(p.get("checkpoints", [])) for p in timeline["phases"])
    print(f"OK: {timeline['title']} | snapshot {timeline['snapshot_date']} | "
          f"{len(timeline['phases'])} phases | {checkpoints} checkpoints")
    return 0


def cmd_show(args: argparse.Namespace) -> int:
    try:
        timeline = load_timeline(args.path)
    except TimelineDataError as error:
        print(f"Status timeline error: {error}", file=sys.stderr)
        return 2
    try:
        tracks = ["all"] + list(track_map(timeline))
        if args.track not in tracks:
            raise ValueError(f"track must be one of {', '.join(tracks)}")
        if args.status not in ("all",) + STATUSES:
            raise ValueError(
                f"status must be one of {', '.join(('all',) + STATUSES)}")
    except ValueError as error:
        print(f"Status timeline error: {error}", file=sys.stderr)
        return 2
    if args.plain:
        sys.stdout.write(format_plain_snapshot(timeline, args.width))
        return 0
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        print("Interactive status timeline requires a terminal; use --plain "
              "for a non-interactive snapshot.", file=sys.stderr)
        return 2
    try:
        action, final_timeline = run_interactive(
            timeline, track=args.track, status=args.status,
            timeline_path=Path(args.path))
    except KeyboardInterrupt:
        return 0
    except (RuntimeError, ValueError) as error:
        print(f"Status timeline error: {error}", file=sys.stderr)
        return 2
    if action == "plain":
        sys.stdout.write(format_plain_snapshot(final_timeline, args.width))
    return 0


def cmd_render_html(args: argparse.Namespace) -> int:
    try:
        timeline = load_timeline(args.path)
    except TimelineDataError as error:
        print(f"Status timeline error: {error}", file=sys.stderr)
        return 2
    skill_dir = Path(__file__).resolve().parent.parent
    template_path = skill_dir / "templates" / "status_timeline.html"
    if not template_path.is_file():
        print(f"Status timeline error: template not found: {template_path}",
              file=sys.stderr)
        return 2
    render_html(timeline, args.output, template_path)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python3 status_timeline.py",
        description="Validate, show, and render project status timeline JSON.")
    sub = parser.add_subparsers(dest="command", required=True)
    validate = sub.add_parser("validate", help="Validate a timeline JSON file")
    validate.add_argument("path", nargs="?", default=DEFAULT_PATH)
    show = sub.add_parser("show", help="Show the terminal timeline viewer")
    show.add_argument("path", nargs="?", default=DEFAULT_PATH)
    show.add_argument("--plain", action="store_true")
    show.add_argument("--width", type=int, default=100)
    show.add_argument("--track", default="all")
    show.add_argument("--status", default="all")
    render = sub.add_parser("render-html", help="Render a standalone HTML dashboard")
    render.add_argument("path", nargs="?", default=DEFAULT_PATH)
    render.add_argument("-o", "--output", default="docs/status_timeline.html")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "validate":
        return cmd_validate(args)
    if args.command == "show":
        return cmd_show(args)
    if args.command == "render-html":
        return cmd_render_html(args)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
