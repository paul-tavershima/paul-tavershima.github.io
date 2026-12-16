# Student Engagement and Academic Performance Across Educational Stages

*An investigation of classroom participation, learning-resource usage and academic outcomes in an LMS-supported learning environment.* Project 02 of **Paul T. Tavershima | Data & Insight**.

Live page: https://paul-tavershima.github.io/project-02-student-engagement-academic-performance/

## Research question
How are students' classroom participation and LMS activity associated with academic performance across educational stages, and how do these relationships differ between middle-school and high-school students?

## Background
Learning platforms record activity that can look like a measure of engagement. Engagement is multidimensional (Fredricks et al., 2004) and recorded activity captures only part of it. This project examines what four recorded indicators can and cannot say about performance.

## Objectives
Describe indicators by stage; quantify and compare their association with performance (formal tests for stage differences); define transparent relative engagement–performance groups; test adjusted associations; translate findings into evidence-graded recommendations.

## Dataset
xAPI-Edu-Data (Kalboard 360 LMS; Amrieh, Hamtini & Aljarah, 2016): 480 records, 17 columns, CC BY-SA 4.0. The file was obtained from public GitHub mirrors (four byte-identical copies, SHA-256 `49c8c699…a69f`) and **has not been compared with the OpenML/Kaggle original**. No student ID. See `data/README.md`.

## Methodology
Audit and sensitivity versions (480/478/479/480); Spearman ρ with Bonett–Wright CIs; Fisher-z and bootstrap tests of stage differences (Holm); Kruskal–Wallis with ε²; stage-relative percentile-composite groups with seven alternative definitions; ordinal logistic regression with diagnostics. See `methodology.md`.

## Key findings
- ρ with performance: resource visits .66, raised hands .65, announcement views .55, discussion .32 (n = 480).
- Stage differences are supported only for discussion (lower level .13, middle .44, high .54; Holm p = .003). High vs middle school is not supported for any indicator. High school has only 33 records.
- Performance mix does not differ clearly by stage (p = .131, V = .086).
- Adjusted: raised hands OR 2.20 and resource visits OR 2.36 per SD persist; announcements and discussion do not. Recorded absence above 7 days is the strongest correlate.
- Group A (low/Low) 92, B (high/Low) 0, C (low/High) 1, D (high/High) 77.

## Educational implications
Use activity as a prompt for conversation alongside attendance and formative assessment; do not read discussion counts as learning; avoid universal thresholds; validate any early-warning flag on new cohorts. Evidence levels are in the report.

## Limitations
Association only; one institution; no student ID (independence unverifiable, no longitudinal inference); high school n = 33; one conflicting stage–grade record; undocumented indicator construction; in-sample model fit; mirror-sourced data.

## Contents
| Path | Content |
|---|---|
| `index.html` | Project web page |
| `report/` | Full report (PDF, DOCX), executive summary (HTML, PDF, MD) |
| `dashboard/` | Static interactive dashboard (data embedded; no backend) |
| `notebooks/` | 01 audit, 02 exploration, 03 association, 04 profiles and models |
| `data/` | Raw file, working copy, dictionary, cleaning log, documentation |
| `outputs/charts`, `outputs/tables` | Figures (PNG; web copies in `web/`) and 34 CSV tables |
| `scripts/` | Builders for page, dashboard, report and summary; shared wording; references |
| `references/` | APA list and BibTeX |

## Reproducibility
```
pip install -r requirements.txt
cd notebooks && jupyter nbconvert --to notebook --execute --inplace 0*.ipynb   # run in order 01 to 04
cd .. && python scripts/refs.py && python scripts/build_dashboard.py && python scripts/build_page.py
python scripts/build_report.py     # needs LibreOffice
python scripts/build_summary.py    # needs pandoc and Playwright
```
Seed 42 is used for bootstrap and permutation steps. Updating the dashboard: re-run `scripts/build_dashboard.py`, which embeds `data/xapi-working.csv`.

## References
See `references/references.md` (APA 7) and `references/references.bib`.

## Licence
Data and derived data: CC BY-SA 4.0 (Amrieh et al.). Original analysis, text and code: © Paul T. Tavershima.

*Project 03 is planned and has not been completed.*
