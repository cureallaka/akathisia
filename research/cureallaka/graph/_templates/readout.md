---
id: readout/<slug>
type: readout
schema_version: 3
title: "<READOUT name — copy the registry's READOUT string>"
aliases: []
status: active
created: <YYYY-MM-DD>
last_review: <YYYY-MM-DD>
reviewed_by: []
readout_kind: RATING_SCALE         # RATING_SCALE | CLINICAL_INTERVIEW | ACTIGRAPHY | ACCELEROMETRY |
                                   # ELECTROPHYSIOLOGY | AUTONOMIC | PET | SPECT | MRI |
                                   # BLOOD_BIOMARKER | GENETIC | OTHER
construct: GLOBAL                  # GLOBAL for RATING_SCALE / CLINICAL_INTERVIEW / OTHER;
                                   # OBJECTIVE_MOTOR for ACTIGRAPHY / ACCELEROMETRY;
                                   # PHYSIOLOGICAL for ELECTROPHYSIOLOGY / AUTONOMIC / MRI and PET
                                   # whose READOUT contains "FDG";
                                   # PHARMACOLOGICAL_CAUSE for other PET and SPECT;
                                   # RISK_MARKER for BLOOD_BIOMARKER / GENETIC
---

<One line naming the readout.>

## Open questions