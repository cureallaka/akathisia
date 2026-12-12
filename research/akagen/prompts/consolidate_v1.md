CONSOLIDATION PASS (stage 2.5b). You are given mechanism entries that have already been
canonicalized once. Some entries are still the SAME mechanism under different names.

Merge ONLY when you are confident: same receptor/circuit/cellular target AND same
dysfunction direction AND same underlying physiology. Do NOT merge:
- across different states if the entry names a state (acute vs tardive vs withdrawal) —
  supersensitivity mechanisms are NOT the same as acute blockade mechanisms;
- across opposite directions (overactive vs underactive);
- mechanisms that merely touch the same transmitter system (GABA problems and glutamate
  problems are different entries even when co-listed).

Output ONLY a JSON array of merge instructions - no prose, no fences:
[{"id": "<entry name exactly as given>", "merge_into": "<the name of the entry it duplicates>"}]
The merge_into name MUST be one of the entry names in the input list. Only output entries
that genuinely duplicate another. If nothing duplicates anything, output [].
