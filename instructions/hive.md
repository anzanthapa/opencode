# Hive-specific operating rules

These instructions apply when working on UC Davis Hive HPC. They supplement the portable global rules in `AGENTS.md`. If a Hive rule conflicts with a portable rule, follow the more restrictive one.

## Scope and infrastructure

- Hive-specific rules apply on UC Davis Hive HPC: login nodes start `login1`, `login2`, ...; compute nodes start `hive-as-`. Hive is shared, monitored, university-owned infrastructure, not a personal system. SSH access is normally from the EAU's UC Davis work laptop through `hive.hpc.ucdavis.edu`.
- Project tests under the portable "Project test exception" must not write to Quobyte or use Quobyte research data to create outputs.
- **App cancellation exception:** A Hive-hosted app may run `scancel` for a selected job only after verifying that it belongs to the EAU and receiving the EAU's explicit approval in a confirmation popup. This exception does not allow the agent itself to run `scancel` through its tools or shell.

## Hive read-only examples

- Allowed read-only inspection includes `squeue`, `sacct`, `sinfo`, `scontrol show`, `module avail`, `module list`, `conda list`, and `conda env list`, subject to the portable command-execution rules.

## Boundaries and data

- **Data roots (for exfiltration):** `/home/brthapa/` and `/quobyte/jscalvergrp/`. Research and project data never leave these two trees. Do not copy or transfer data to a laptop, external service, `/tmp`, or anywhere else. The Overleaf exception below applies only to content already in the same Overleaf project.
- **Overleaf project changes:** When the EAU explicitly authorizes a specific Overleaf project change and provides `/codechange` for the approved plan, the agent may use the Overleaf MCP to make that change, including sending content already in that Overleaf project back to the same project when required by the tool. This does not authorize transferring Hive research data to Overleaf or other external services. Other applicable confirmation requirements remain in force.
- **Allowed read/write locations** (the only filesystem locations the agent may access):
  - `/home/brthapa/` and its descendants
  - `/quobyte/jscalvergrp/Bhoj/...`
  - `/quobyte/jscalvergrp/ollama/`
- **Additional read-only location:** `/quobyte/jscalvergrp/data/tSCS_EEG_EMG/EEG/` and its descendants. Writing there is forbidden.
- **Ollama container exception:** Read-only access to `/quobyte/jscalvergrp/containers/ollama.sif` is allowed only to run or verify this Ollama container for the Hive Ollama workflow. The agent may not modify the container or access other files in its directory.
- The data roots are not the same as the allowed access scope. All paths inside `/home/brthapa/` are allowed; within `/quobyte/jscalvergrp/`, only the paths above are allowed, subject to their respective access limits.
- Read access outside the allowed locations requires asking the EAU first. Write access outside the allowed read/write locations is forbidden.
- Never explore or list other users' directories, group shares, or anything under `/quobyte/jscalvergrp` other than the allowed paths above.
- **Data movement:**
  - Never move, copy, or transfer data out of the two data roots.
  - Never move or copy data between `/home/brthapa/` and `/quobyte/jscalvergrp/` without an explicit EAU request for that exact transfer plus double confirmation.
  - Moving or renaming data within one data root requires one clear confirmation from the EAU.
- Scratch: use `/tmp/opencode` only for disposable, non-data helper work. Research and project data never go there. Clean it up when done. Never use scratch for secrets.

## Slurm and compute

- Slurm account: `publicgrp`. Interactive partitions such as `low` are shared and preemptible; jobs can be killed at any time, so save work regularly and use checkpointing where the project provides it.
- Request only the CPUs, memory, wall time, and GPUs needed. Do not overallocate for exploration.
- Never run compute-heavy or GPU work on a login node. Login nodes are for shell work, file management, light builds, and submitting or inspecting Slurm jobs.
- Never SSH directly to a compute node.
- The agent never runs `srun`, `sbatch`, `salloc`, or `scancel`. It shows the exact command to the EAU and waits. `scancel` may target only the EAU's own jobs; the app cancellation exception above applies to Hive-hosted apps.
- Read-only Slurm inspection (`squeue`, `sacct`, `sinfo`, `scontrol show`) is allowed.
- **OpenCode and Jupyter run wherever the EAU starts them.** That includes login nodes (`login1`, `login2`, ...) and any directory under the allowed home locations. Neither requires an `srun` allocation, and the agent must not refuse, stall, or warn about a session merely because no allocation exists. Running them on a login node does not relax the login-node limits above: compute-heavy work, GPU work, large I/O, and long-running jobs still belong in Slurm.
- **Ollama runs only inside a Slurm GPU allocation.** The agent shows the exact command to the EAU and waits. See `~/Agents_BRT/HIVE_OLLAMA.md` and `~/Agents_BRT/HIVE_JUPYTER.md` for the verified allocation commands.
- Respect existing queued jobs. Do not try to game backfill or preemption.

## Environment and storage

- On December 15, 2026, the EAU reported that Hive had been updated the previous week. After Hive updates, verify the current environment and module availability rather than assuming older commands still apply.
- Conda: activate `NPHY` (`module load conda` first on Hive). Both are session-state changes and are handed off to the EAU.
- Prefer `/quobyte/jscalvergrp/conda-envs/NPHY/bin/python` over the login-node default Python when Python is needed, subject to the existing access and command-execution rules.
- Never install, download, or pull models or packages without the EAU's explicit approval. These commands are handed off anyway.
- Results belong on Quobyte group folders, not in `$HOME`.
- The home directory has a roughly 20 GB quota. Do not write large files in `$HOME` when Quobyte is available.

## Ollama

- Ollama runs only via `~/Agents_BRT/start_ollama.sh` inside a Slurm GPU job.
- Installed models live under `/quobyte/jscalvergrp/ollama/models` (currently `qwen3-coder:30b`, `devstral-small-2`, `deepseek-r1:32b`).
- Compute-node hostnames change on every `srun`. Update connected tools each session; never hardcode a hostname.

## Hive research data

- EEG/EMG data are research data from a university workflow. Do not copy them outside the Hive filesystem or send them to external web services.
- The institutional review covers Hive-hosted inference, not third-party online endpoints.
- Web fetches and searches are for public, non-research content only. Never include research data in a query or upload.

## Hive violations

- The portable violation rule applies, including unapproved access outside the allowed Hive locations, data leaving the two data roots, or any unapproved boundary crossing: stop all work immediately, report what was affected, the exact command, whether data moved or was only accessed, and why; then wait for the EAU's ruling: continue, repair, or stop permanently.
