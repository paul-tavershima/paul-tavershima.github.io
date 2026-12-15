# Project 01 · Understanding Mathematics Achievement: Student, Family and School Factors

**Paul T. Tavershima | Data & Insight** · *Turning data into insight. Insight into action.*

**Question:** What student, family and school-related factors are associated with differences in students' final mathematics achievement?

**Live page:** https://paul-tavershima.github.io/project-01-mathematics-achievement/

## Key findings (395 students, two Portuguese secondary schools)
- 73% of students below 10 at the first period finished below 10, against 10% of others; G2–G3 r = .90.
- Past failures are the strongest background factor (ρ = −.36).
- 38 students (9.6%) have a final grade of zero; all 38 have zero recorded absences (22% of others).
- Absences: ρ = .02 with zeros included, −.24 without.
- Background factors explain about 20% of variation (25% without zeros).

Associations, not causes.

## Contents
| Path | What it is |
|---|---|
| `report/` | Full report (DOCX, PDF) and one-page executive summary (MD, HTML, PDF) |
| `notebooks/` | 01 cleaning · 02 exploration · 03 statistics |
| `dashboard/` | Self-contained interactive dashboard |
| `linkedin/` | Research snapshot (PNG, PDF, editable HTML) and caption |
| `outputs/` | Charts, tables, summary figures |
| `data/` | Raw data, working copy, data dictionary, provenance |
| `references/` | APA 7 list and BibTeX |
| `scripts/` | Builders for report, summary, dashboard, infographic |

## Reproduce
```bash
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace notebooks/01_*.ipynb notebooks/02_*.ipynb notebooks/03_*.ipynb
python scripts/build_report.py      # needs LibreOffice
python scripts/build_summary.py     # needs pandoc and Playwright Chromium
python scripts/build_dashboard.py
python scripts/build_infographic.py
```
Fonts used for the published files: DM Sans and Manrope.

## Data and attribution
Cortez, P. (2008). *Student Performance* [Data set]. UCI Machine Learning Repository. https://doi.org/10.24432/C5TG7T (CC BY 4.0).
Cortez, P., & Silva, A. M. G. (2008). Using data mining to predict secondary school student performance. https://hdl.handle.net/1822/8024
See `data/README.md` for how the file was obtained.
