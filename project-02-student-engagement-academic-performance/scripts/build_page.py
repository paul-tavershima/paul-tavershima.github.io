"""Builds index.html (the project web page) from content.py."""
import pathlib, sys, html
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import content as C
ROOT = pathlib.Path(__file__).resolve().parent.parent
e = html.escape
def fig(f):
    return f'''<figure class="chart" id="{f['id'].lower()}"><h3>{f['id']} · {e(f['title'])}</h3>
<div class="fs"><img src="outputs/charts/web/{f['file']}.webp" alt="{e(f['title'])}: {e(f['shows'][:150])}…" loading="lazy" width="1400" height="600"></div>
<dl class="five"><div><dt>1 · The question</dt><dd>{e(f['q'])}</dd></div><div><dt>2 · How to read it</dt><dd>{e(f['read'])}</dd></div><div><dt>3 · What the evidence shows</dt><dd>{e(f['shows'])}</dd></div><div><dt>4 · Why it matters</dt><dd>{e(f['matters'])}</dd></div><div class="cannot"><dt>5 · What it cannot establish</dt><dd>{e(f['cannot'])}</dd></div></dl></figure>'''
F = {f['id']: f for f in C.FIGS}
page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="How are classroom participation and LMS activity associated with academic performance across educational stages? A study of 480 student records by Paul T. Tavershima.">
<title>Student Engagement and Academic Performance | Paul T. Tavershima</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Manrope:wght@700;800&display=swap" rel="stylesheet">
<style>
:root{{--navy:#10263F;--teal:#16A6A0;--aqua:#65D5D0;--gold:#E9A943}}*{{box-sizing:border-box}}body{{margin:0;background:#f5f8fa;color:#26394b;font:16px/1.7 "DM Sans",sans-serif}}
.wrap{{width:min(900px,calc(100% - 32px));margin:auto}}header{{background:linear-gradient(120deg,#10263F,#164b5b);color:#fff;padding:30px 0 36px}}
nav{{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;font-size:.82rem}}nav a{{color:var(--aqua);text-decoration:none;font-weight:700}}
h1,h2,h3{{font-family:"Manrope",sans-serif;line-height:1.25}}h1{{font-size:clamp(1.7rem,5vw,2.5rem);letter-spacing:-.03em;margin:26px 0 10px}}h2{{color:var(--navy);font-size:1.4rem;margin:44px 0 10px;scroll-margin-top:12px}}h3{{color:var(--navy);font-size:1.02rem;margin:0 0 8px}}
header p{{max-width:720px;color:#e0edf1;margin:0 0 8px}}a{{color:#0f7d79}}
.btns{{display:flex;flex-wrap:wrap;gap:9px;margin-top:20px}}.btns a{{background:#fff;color:var(--navy);padding:9px 15px;border-radius:9px;font-weight:700;text-decoration:none;font-size:.88rem}}.btns a:first-child{{background:var(--gold)}}
.toc{{background:#fff;border:1px solid #e2eaee;border-radius:14px;padding:14px 20px;margin-top:24px;font-size:.9rem}}.toc ol{{columns:2;margin:6px 0 0;padding-left:20px}}.toc li{{margin:2px 0}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:13px}}.card{{background:#fff;border:1px solid #e2eaee;border-left:4px solid var(--teal);border-radius:14px;padding:16px 20px}}.card p{{margin:0}}.card b.big{{display:block;font:800 1.9rem "Manrope",sans-serif;color:var(--navy)}}.card.gold{{border-left-color:var(--gold)}}
figure.chart{{margin:20px 0;background:#fff;border:1px solid #e2eaee;border-radius:14px;padding:16px}}.fs{{overflow-x:auto}}.fs img{{width:100%;height:auto;display:block}}
dl.five{{margin:12px 0 0;display:grid;gap:8px}}dl.five div{{background:#f5f8fa;border-radius:10px;padding:9px 13px}}dl.five dt{{font:800 .72rem "Manrope",sans-serif;letter-spacing:.06em;text-transform:uppercase;color:#0f7d79}}dl.five dd{{margin:2px 0 0;font-size:.92rem;line-height:1.55}}dl.five .cannot{{background:#fdf3e1}}dl.five .cannot dt{{color:#8a5a0c}}
.note{{background:#fdf3e1;border-left:4px solid var(--gold);border-radius:10px;padding:12px 16px;font-size:.92rem;margin:14px 0}}
table{{border-collapse:collapse;width:100%;font-size:.88rem;background:#fff}}th,td{{padding:7px 9px;border-bottom:1px solid #e2eaee;text-align:left}}th{{color:var(--navy);background:#eef4f6}}.tw{{overflow-x:auto}}
footer{{background:#0b1d30;color:#c3d0da;padding:20px 0;font-size:.8rem;margin-top:45px}}footer a{{color:var(--aqua)}}li{{margin:4px 0}}.source{{overflow-wrap:anywhere;font-size:.88rem}}
@media(max-width:700px){{.grid{{grid-template-columns:1fr}}.toc ol{{columns:1}}.fs img{{min-width:680px}}.hint{{display:block!important}}}}.hint{{display:none;font-size:.78rem;color:#53697c;margin:4px 0 0}}
</style></head><body>
<header><div class="wrap"><nav><strong>PAUL T. TAVERSHIMA | DATA &amp; INSIGHT</strong><a href="../index.html#projects">← Back to portfolio</a></nav>
<p style="margin-top:22px;color:var(--aqua);font-weight:700;font-size:.8rem;letter-spacing:.08em">PROJECT 02 · EDUCATION &amp; LEARNING</p>
<h1>{e(C.TITLE)}</h1><p>{e(C.SUB)}</p>
<div class="btns"><a href="report/student-engagement-report.pdf">Read the report (PDF)</a><a href="report/executive-summary.html">Executive summary</a><a href="dashboard/">Interactive dashboard</a><a href="#links">Notebooks &amp; data</a></div></div></header>
<main class="wrap">
<nav class="toc" aria-label="Page sections"><b>On this page</b><ol><li><a href="#intro">Introduction</a></li><li><a href="#why">Why it matters</a></li><li><a href="#question">Research question</a></li><li><a href="#dataset">About the dataset</a></li><li><a href="#method">How the analysis was done</a></li><li><a href="#findings">Key findings</a></li><li><a href="#visuals">Visual evidence</a></li><li><a href="#groups">Student groups requiring attention</a></li><li><a href="#educators">What this means for educators</a></li><li><a href="#limits">Limitations</a></li><li><a href="#links">Report, data and references</a></li><li><a href="#next">Research continuation</a></li></ol></nav>

<h2 id="intro">1. Introduction</h2>
<p>Learning platforms record what students do: how often they open materials, read announcements or join discussions. Teachers also note participation in class. This project asks what those records can and cannot tell us about academic performance, and whether the picture changes between educational stages.</p>
<p>It is an observational study of 480 student records from one learning management system (LMS). It describes associations. It does not show that more activity causes better results.</p>

<h2 id="why">2. Why it matters</h2>
<p>Schools and platforms increasingly show activity dashboards, and it is tempting to treat a busy student as a successful one. Learning-analytics research has repeatedly found that LMS activity relates to outcomes but that the relationship depends on the course and context (Macfadyen &amp; Dawson, 2010; Conijn et al., 2017; Gašević et al., 2016). Engagement is also more than clicks: it has behavioural, emotional and cognitive sides (Fredricks et al., 2004), and counts of activity capture only part of it (Henrie et al., 2015). Knowing which recorded signals are informative, and where they mislead, helps educators use platform data fairly.</p>

<h2 id="question">3. Research question</h2>
<div class="note" style="background:#e8f7f6;border-color:var(--teal)"><b>{e(C.RQ)}</b></div>

<h2 id="dataset">4. About the dataset</h2>
<p><b>xAPI-Edu-Data</b> (Amrieh et al., 2016) holds 480 student records from the Kalboard 360 LMS, collected through the Experience API, with 17 columns and no missing values. Performance is a three-level category: Low, Medium, High. Four indicators are recorded on a 0–100 scale: <i>raised hands</i> (classroom participation), <i>resource visits</i>, <i>announcement views</i> and <i>discussion participation</i>. The data cover lower-level, middle-school and high-school students, with 199, 248 and 33 records.</p>
<div class="tw"><table><tr><th>Stage</th><th>Low</th><th>Medium</th><th>High</th><th>Total</th></tr><tr><td>Lower level</td><td>65</td><td>79</td><td>55</td><td>199</td></tr><tr><td>Middle school</td><td>54</td><td>118</td><td>76</td><td>248</td></tr><tr><td>High school</td><td>8</td><td>14</td><td>11</td><td>33</td></tr><tr><td><b>All</b></td><td>127</td><td>211</td><td>142</td><td>480</td></tr></table></div>
<div class="note"><b>Data notes.</b> The dataset is licensed CC BY-SA 4.0. The copy used here comes from public GitHub repositories (four byte-identical copies) because the OpenML and Kaggle pages could not be reached; it has <b>not</b> been compared with the original. There is no student ID, so records may include the same student in different subjects or semesters. Two exact duplicate pairs were kept and tested for sensitivity. One Grade-7 record is labelled lower level, which conflicts with other Grade-7 records; it was not changed. The high-school group has only 33 records, so all high-school results are imprecise. Full details are in the <a href="data/README.md">dataset documentation</a>.</div>

<h2 id="method">5. How the analysis was done</h2>
<ul><li><b>Audit first:</b> structure, ranges, duplicates and stage-by-grade consistency, with a cleaning log. Nothing was silently removed.</li>
<li><b>Describe:</b> counts, percentages, medians and 95% intervals by stage and performance category.</li>
<li><b>Associate:</b> Spearman rank correlations (suitable for an ordered outcome), with confidence intervals; formal and bootstrap tests of stage differences, adjusted for multiple comparisons.</li>
<li><b>Compare groups:</b> Kruskal–Wallis tests, pairwise follow-ups, effect sizes and the probability that a High student scores above a Low student.</li>
<li><b>Adjust:</b> ordinal logistic regression with recorded absence and family variables, diagnostics and sensitivity analyses.</li>
<li><b>Stress-test:</b> four versions of the data (with and without duplicates, with the conflicting stage record dropped or remapped) and seven alternative definitions of relative engagement groups.</li></ul>
<p>Every figure and table can be reproduced from the <a href="https://github.com/paul-tavershima/paul-tavershima.github.io/tree/main/project-02-student-engagement-academic-performance/notebooks">notebooks</a>.</p>

<h2 id="findings">6. Key findings</h2>
<div class="grid">
<div class="card"><b class="big">ρ = .66 · .65</b><p>Resource visits and raised hands are moderately to strongly associated with performance category (n = 480).</p></div>
<div class="card"><b class="big">ρ = .32</b><p>Discussion participation is only weakly associated, and overlaps heavily across categories.</p></div>
<div class="card"><b class="big">Same across stages</b><p>Raised hands, resource visits and announcements show no supported difference between stages. Only discussion does (lower level .13, middle .44, high .54).</p></div>
<div class="card gold"><b class="big">OR 2.2 · 2.4</b><p>After adjustment, raised hands and resource visits keep independent associations; announcements and discussion do not. Recorded absence above 7 days is the strongest correlate (OR 0.05).</p></div></div>
<ul style="margin-top:16px"><li>Performance categories are not clearly different between stages (p = .131), and the high-school group (n = 33) is too small for firm stage comparisons.</li>
<li>Higher point estimates in high school are not evidence of stronger relationships: confidence intervals are wide and formal tests find no difference for three of four indicators.</li>
<li>A high-school versus middle-school difference is not supported for any indicator (for discussion: .10, 95% CI −.21 to .34).</li></ul>

<h2 id="visuals">7. Visual evidence</h2>
<p>Each chart below carries five parts: the question, how to read it, what the evidence shows, why it matters, and what it cannot establish.</p>
<p class="hint">Charts are wide; swipe sideways inside a chart to see the full width.</p>
{''.join(fig(f) for f in C.FIGS)}

<h2 id="groups">8. Student groups requiring attention</h2>
<p>This section describes <b>groups of records</b>, not individual students, and no cut-off for "enough" engagement is proposed.</p>
<ul><li><b>Low engagement and Low performance (Group A, 92 records, 72% of Low).</b> The largest group needing attention. Of these, 91% have recorded absence above 7 days, against 1% of Group D. Absence and low recorded activity occur together; the data cannot separate them.</li>
<li><b>High engagement but Low performance (Group B).</b> No records on the composite definition. This group would be the clearest sign that activity alone is not enough, and it did not appear. It emerges only under looser definitions (for example discussion alone, 20 records), so it should be monitored, not assumed absent.</li>
<li><b>Low engagement but High performance (Group C).</b> One record. Low recorded activity does not always mean low performance, but such cases are rare here.</li>
<li><b>Lower-level students and discussion.</b> Discussion is only weakly related to performance at this stage (ρ = .13), so a quiet discussion record there is a poor signal.</li>
<li><b>High school (n = 33).</b> Too small to identify groups reliably.</li></ul>

<h2 id="educators">9. What this means for educators</h2>
<ul><li>Use recorded activity as a prompt for a conversation, not a verdict. Resource visits and classroom participation track performance as groups, but individual students overlap widely.</li>
<li>Look at attendance and activity together; recorded absence was the strongest competing correlate.</li>
<li>Do not read discussion counts as a proxy for learning, especially for younger students.</li>
<li>Check context: a student with low activity may be working offline, sharing a device or using other materials.</li>
<li>Avoid targets such as "visit resources X times". Nothing here supports a universal engagement threshold, and increasing activity has not been shown to increase learning.</li>
<li>If a school wants predictive use, it should validate on new cohorts first. These models were not validated.</li></ul>

<h2 id="limits">10. Limitations</h2>
<ul><li><b>Association, not causation.</b> Stronger students may be more active, or teachers' recording may reflect their impressions of performance. "Raised hands" is a teacher-recorded indicator and may not be independent of the performance label.</li>
<li><b>One institution</b> and two semesters; not nationally or otherwise representative.</li>
<li><b>No student ID:</b> records may not be independent, so confidence intervals are probably too narrow, and no longitudinal claim is possible.</li>
<li><b>Small high-school group (n = 33)</b> and an inconsistent stage–grade record; stage–grade mapping could not be checked against primary documentation.</li>
<li><b>Undocumented indicator construction:</b> how each 0–100 value was computed is not documented in the sources reached.</li>
<li><b>Performance is three coarse bands</b>, with band cut-offs taken from secondary descriptions.</li>
<li><b>Statistical vs practical significance:</b> p-values are reported alongside effect sizes and intervals (Wasserstein &amp; Lazar, 2016). Pseudo-R² is in-sample. Models are not validated for prediction.</li>
<li><b>Mirror source:</b> the data file was not compared with the OpenML/Kaggle original.</li></ul>

<h2 id="links">11. Report, data and references</h2>
<div class="grid">
<div class="card"><h3>Full report</h3><p><a href="report/student-engagement-report.pdf">PDF</a> · <a href="report/student-engagement-report.docx">Word</a></p></div>
<div class="card"><h3>Executive summary</h3><p><a href="report/executive-summary.html">Web</a> · <a href="report/executive-summary.pdf">PDF</a></p></div>
<div class="card"><h3>Dashboard</h3><p><a href="dashboard/">Interactive, static, mobile-friendly</a></p></div>
<div class="card"><h3>Notebooks</h3><p><a href="https://github.com/paul-tavershima/paul-tavershima.github.io/blob/main/project-02-student-engagement-academic-performance/notebooks/01_data_audit_and_cleaning.ipynb">01 Audit</a> · <a href="https://github.com/paul-tavershima/paul-tavershima.github.io/blob/main/project-02-student-engagement-academic-performance/notebooks/02_exploratory_data_analysis.ipynb">02 Exploration</a> · <a href="https://github.com/paul-tavershima/paul-tavershima.github.io/blob/main/project-02-student-engagement-academic-performance/notebooks/03_engagement_and_performance.ipynb">03 Association</a> · <a href="https://github.com/paul-tavershima/paul-tavershima.github.io/blob/main/project-02-student-engagement-academic-performance/notebooks/04_profiles_and_adjusted_models.ipynb">04 Models</a></p></div>
<div class="card"><h3>Dataset documentation</h3><p><a href="data/README.md">Source, licence, quality report</a> · <a href="data/data_dictionary.csv">Dictionary</a> · <a href="data/cleaning_log.csv">Cleaning log</a> · <a href="methodology.md">Methodology</a></p></div>
<div class="card"><h3>Tables and references</h3><p><a href="https://github.com/paul-tavershima/paul-tavershima.github.io/tree/main/project-02-student-engagement-academic-performance/outputs/tables">34 result tables (CSV)</a> · <a href="references/references.md">References</a> · <a href="README.md">README</a></p></div></div>
<h3 style="margin-top:22px">References</h3><ul class="source">{''.join('<li>'+__import__('re').sub(r'(https://[^\s]+)',r'<a href="\1">\1</a>',__import__('re').sub(r'\*([^*]+)\*',r'<i>\1</i>',e(a))) +'</li>' for _,a,_ in __import__('refs').REFS)}</ul>

<h2 id="next">12. Research continuation</h2>
<p><b>Project 03 is planned and has not been completed.</b> It will examine how conflict and displacement coincide with food-security pressures across selected African countries, using FAOSTAT and UCDP country-year data. See the <a href="../project-briefs.html#project-03">Project 03 brief</a> for its stated scope. Any findings will be published only when that work is finished.</p>
</main>
<footer><div class="wrap">© Paul T. Tavershima | Data &amp; Insight · Data: xAPI-Edu-Data, CC BY-SA 4.0 (see dataset documentation) · <a href="../index.html">Portfolio home</a></div></footer>
</body></html>'''
(ROOT/'index.html').write_text(page)
print(len(page))
