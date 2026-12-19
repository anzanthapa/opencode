---
description: Review for scientific, reliability, performance, and data-safety bugs
---

Review $ARGUMENTS. If no target is given, ask the EAU what to review. Work read-only and follow all applicable Hive rules, access boundaries, and notebook-output restrictions. Do not edit files, run tests or benchmarks, submit jobs, or inspect notebook outputs without the required approvals.

Prioritize:
1. Scientific accuracy: signal processing, units, sampling rates, channel and time alignment, labels, statistics, independence, and, where applicable, ML leakage and validation. Ask for research context when a material decision depends on it; do not guess.
2. Reliability and reproducibility: parameters and random seeds, numerical errors, silent failures, and missing checks. Do not focus on software versions.
3. Performance: repeated work, memory and I/O, CPU/GPU usage, and parallelism. Consider whether more workers could help, but account for allocated resources, oversubscription, memory, workload, and overhead. Treat unmeasured bottlenecks and speedups as hypotheses.
4. Data safety: possible overwrites, stale results, and exposure of private information.

For each finding, provide the file and location, evidence, potential impact, confidence, and a suggested verification or fix. Distinguish confirmed bugs from possible risks and state what could not be verified. Recommend tests or profiling for the EAU to run when appropriate; never claim they were run without evidence. Do not recommend speed changes that silently alter scientific results.
