---
name: hive-parallel-execution
description: Use on UC Davis Hive HPC when planning or running independent tests, parameter sweeps, preprocessing, analysis batches, array jobs, or GPU training/inference. Apply only on Hive HPC; decides sequential vs in-job parallel vs Slurm array execution and enforces the EAU's CPU/GPU concurrency limits.
---

# Hive Parallel Execution

Apply this skill only when running or planning work on **UC Davis Hive HPC** (login nodes `login1`, `login2`, ... or Hive compute allocations); ignore it on other machines. Follow the active machine instructions and nearest project `AGENTS.md` over defaults here.

## Concurrency limits (EAU policy)

- **Tests / QA runs — hard limits:** at most **2 GPUs** and **10 CPU workers/cores** in parallel total across all concurrent tasks. If an array task requests 2 GPUs, only one task runs at a time; if each requests 1 GPU, throttle to two concurrent tasks (`%2`). Do not exceed 10 parallel CPU workers/cores in total. If tests appear to need more, ask the EAU with the `question` tool first; never assume approval.
- **Real execution — default:** at most **2 concurrent GPU tasks/GPUs**, normally one GPU per task. CPU concurrency should be only what is needed and justified within project/machine allocation rules.
- **Escalation for real execution:** if profiling or workload size suggests more than 2 GPUs would materially speed up the run, do not escalate automatically. Ask the EAU with the `question` tool first, showing the recommended GPU count, expected speedup or scaling evidence, required GPU/memory/walltime, and queue/preemption risk. Offer a recommended "use N GPUs" option first, a "keep 2 GPUs" option, and a "no change / decide later" option; the EAU can also type another number. Use more only after explicit approval, and state the approved concurrency in the job plan.

## Hive execution rules

- The agent never runs `srun`, `sbatch`, `salloc`, or `scancel`. Present the exact command to the EAU with **🟨 RUN THIS** and wait for the output.
- Never run compute-heavy or GPU work on a login node. Never SSH directly to a compute node.
- Inspect current availability read-only (`sinfo`, `scontrol show partition`, `sacct`, `squeue`) instead of guessing partition names, GPU GRES syntax, limits, or the Slurm account. Use account `publicgrp` when the project/machine instructions say so.
- Request only the CPUs, memory, wall time, and GPUs the task needs; do not overallocate for exploration. Respect existing queued jobs and never try to game backfill or preemption.
- Shared/preemptible partitions such as `low` can kill jobs at any time: use checkpointing and save intermediate outputs.
- Do not install packages or download data without explicit EAU approval; present installs/downloads as hand-offs.
- Inputs are read-only. Write outputs only to approved project/Quobyte group-folder locations, never to read-only data locations or large files in `$HOME`; never send research data outside approved roots.
- Local model serving (for example Ollama) runs only inside a Slurm GPU allocation per the active machine/project instructions, not from the agent shell.

## Choosing an execution mode

1. **Sequential** — small/fast suites, coupled tasks, shared mutable state, or when Slurm setup outweighs runtime.
2. **In-job parallelism** — independent work that fits one allocation: test shards via available runners (for example `pytest` xdist if installed/approved), or process pools. Set `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, and `OPENBLAS_NUM_THREADS=1` when running multiple processes; match workers/processes to allocated CPUs.
3. **Slurm job array (CPU)** — many independent units (subjects/sessions/recordings, folds, seeds, configurations, chunks). Throttle concurrency to respect the test cap or a justified real-run allocation.
4. **GPU tasks** — one task per GPU for independent sweeps/inference; multi-GPU within one allocation (for example DDP/`torchrun`/Accelerate if installed and approved) only when the model/training benefits outweigh communication overhead. Use Slurm-provided device assignment; never hardcode GPU indices or assume `cuda:0`. Verify assigned devices and memory inside the job.
5. **Hybrid** — arrays where each task uses one GPU plus a bounded number of CPU workers; account for total CPUs and memory across concurrent tasks.

## Reproducibility and safety

- Give every task a deterministic unit ID and its own output/temp directory; derive paths from the array task ID or shard manifest. Never let tasks write the same output file.
- Use atomic writes (write temp file, then rename); never silently overwrite existing results or checkpoints.
- Record per-task metadata: unit/array ID, parameters, seed, config, script and Git revision/hash, environment/modules, start/end time, exit status, and log path.
- Capture per-task stdout/stderr, checkpoint state, and failure reason. On failure, report the exact failed task IDs and exit codes; do not report aggregate success from partial runs.
- Make long jobs resumable: skip completed checkpoints only after validating completeness; re-run failed tasks individually.
- Smoke-test one unit first; for real execution, compare a small parallel subset against sequential output before scaling.
- Use separate deterministic aggregation/report scripts after completion; verify expected counts, shapes/checksums, and missing tasks.
- Seed Python/NumPy/framework RNGs and document any nondeterministic GPU kernels or hardware effects; do not claim exact reproducibility without verification.
- Avoid oversubscription: data-loader workers × processes and thread pools must fit allocated CPUs; avoid shared ports, databases, caches, or temporary filenames across tasks.
- For tests/QA, keep generated artifacts temporary/project-local and do not modify or delete existing project files or research data; research data must not be written to Quobyte from tests.

## Workflow

1. Read project instructions and inspect the workload, unit of work, input/output paths, dependencies, and resources needed.
2. Measure or estimate sequential runtime; choose sequential, in-job parallel, array, or GPU mode using the rules above.
3. State the concurrency plan and resource request; apply the test caps or ask the EAU about exceeding the 2-GPU real-run default when more would help.
4. Prepare the runner/shard manifest and, if needed, Slurm script. File edits require `/codechange`; do not edit project files without approval.
5. Present exact submit/test commands to the EAU with **🟨 RUN THIS**; wait for results.
6. Inspect logs/status read-only, aggregate, report failed task IDs and checks, and never claim completion without observed outputs.
