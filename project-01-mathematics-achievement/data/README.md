# Data

**Dataset:** Cortez, P. (2008). *Student Performance* [Data set]. UCI Machine Learning Repository. https://doi.org/10.24432/C5TG7T
**Official page:** https://archive.ics.uci.edu/dataset/320/student+performance
**Licence:** Creative Commons Attribution 4.0 International (CC BY 4.0). Redistribution with attribution is permitted.
**File used:** `student-mat.csv` (Mathematics; 395 rows, 33 columns). `student-por.csv` is not used.
**Accessed:** 15 December 2026.

## Provenance
The UCI host could not be reached from the analysis environment, so `raw/student-mat.csv` was retrieved from public GitHub copies. A semicolon-delimited copy and a comma-delimited copy held identical values. The semicolon copy (e.g. https://github.com/mohyA81/student-performance-analysis) is stored here unchanged.
SHA-256 (LF line endings): `e47f9ee225e1ee6e69b7564e6dac7123e80b8486677fe111f351964cef5dec80`

It has **not** been compared byte-for-byte with a UCI download. To verify:
1. Download the ZIP from the official page and extract `student.zip`, then `student-mat.csv`.
2. Run `sha256sum student-mat.csv`, or replace `raw/student-mat.csv` and re-run the notebooks. All results should be identical.

## Files
- `raw/student-mat.csv`: original, never edited
- `student-mat-working.csv`: created by notebook 01; adds `zero_final` and `below_10`
- `data_dictionary.csv`: all 33 variables
