# Dataset documentation: xAPI-Edu-Data

## Source and attribution
- **Name:** xAPI-Edu-Data (Students' Academic Performance Dataset), collected from the Kalboard 360 learning management system (LMS) using the Experience API (xAPI).
- **Creators:** Elaf Abu Amrieh, Thair Hamtini and Ibrahim Aljarah (University of Jordan).
- **Associated publication:** Amrieh, E. A., Hamtini, T., & Aljarah, I. (2016). Mining educational data to predict student's academic performance using ensemble methods. *International Journal of Database Theory and Application, 9*(8), 119–136.
- **Public catalogue entry:** OpenML dataset ID 43415 (listed with a collection date of 26 November 2016).
- **Licence:** CC BY-SA 4.0, as recorded in the MaRDI catalogue entry for the OpenML dataset. Redistribution is permitted with attribution and under the same licence. This copy of the raw file is therefore included, and **the raw file in `raw/` remains under CC BY-SA 4.0**. Derived files in this folder are shared under the same terms.

## Provenance of the file in this repository (mirror disclosure)
The OpenML and Kaggle pages could not be reached from the build environment. The file was therefore obtained from public GitHub repositories that republish it. Four independent repositories hold a **byte-identical** copy (480 rows, 17 columns):

| SHA-256 (LF line endings) |
|---|
| `49c8c699b5abadf599a30120e1e86a0ddff4a64946dbdae09c6198eb2165a69f` |

A fifth repository holds a trimmed 13-column variant; it was **excluded**.

**This file has not been compared with the OpenML/Kaggle original, so it must not be described as byte-identical to it.** Agreement among four mirrors, and with the structure published in the literature (480 records, 16 features plus the class label), is reassuring but is not proof. Anyone can verify the file against the original by computing its SHA-256 and comparing the values after downloading the original.

## Structure
480 records, 17 columns, no missing values, no student identifier. The four engagement indicators (raised hands, resource visits, announcement views, discussion participation) all lie between 0 and 100. See `data_dictionary.csv` for variable definitions.

## Files
| File | Content |
|---|---|
| `raw/xAPI-Edu-Data.csv` | Unedited raw file |
| `xapi-working.csv` | Working copy with derived columns (`y`, `absent_gt7`, `dup_second_copy`, `stage_grade_flag`, `stage_remapped`) |
| `data_dictionary.csv` | Variable definitions |
| `cleaning_log.csv` | Every data-quality finding and the action taken |

## Data-quality report (summary)
- **Duplicates:** two exact duplicate row pairs. They may be errors or genuine identical records; with no student ID this cannot be decided. All 480 rows are kept. A 478-row sensitivity version is analysed.
- **Stage–grade inconsistency:** one record labelled "lower level" is in Grade 7, whereas 100 other Grade-7 records are "middle school". Three Grade-5 records are ambiguous because the source documentation for the stage boundaries could not be verified. Nothing was reassigned. Two sensitivity versions (drop the Grade-7 record; remap Grade 5 and Grade 7 to middle school) are reported.
- **Labels:** nationality and place-of-birth spellings are inconsistent; these variables are not used.
- **Engagement scale:** how the four indicators were computed by the platform is not documented in the sources reached, so values are treated as ordinal-quality and analysed by rank.
- **Performance category:** Low, Medium and High are bands of a final mark. Published secondary descriptions give Low 0–69, Medium 70–89, High 90–100; this was not confirmed against the primary source.

## Limitations
One institution; not a national sample; two semesters; no student ID, so no longitudinal or within-student analysis; observations may not be independent; engagement is recorded activity, not learning.
