"""Builds the DOCX report and converts it to PDF. Run from the project root after the notebooks:
    python scripts/build_report.py      (needs LibreOffice for the PDF)"""
import re, subprocess, sys, pathlib, json
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from pypdf import PdfReader
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from refs import REFS

ROOT = pathlib.Path(__file__).resolve().parent.parent
T = lambda n: pd.read_csv(ROOT/'outputs/tables'/f'{n}.csv')
R = json.load(open(ROOT/'outputs/results.json'))
NAVY, TEAL = RGBColor(0x10,0x26,0x3F), RGBColor(0x0F,0x7D,0x79)
TITLE = 'Understanding Mathematics Achievement: Student, Family and School Factors'

def p3(p): return '< .001' if p < .001 else f'{p:.3f}'.replace('0.', '.', 1)
def f2(x): return f'{x:.2f}'.replace('-', '−')
def f1(x): return f'{x:.1f}'.replace('-', '−')

def build(toc):
    d = Document()
    s = d.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(2.3); s.top_margin = s.bottom_margin = Cm(2.2)
    s.different_first_page_header_footer = True
    st = d.styles['Normal']; st.font.name = 'DM Sans'; st.font.size = Pt(11)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), 'DM Sans')
    st.paragraph_format.space_after = Pt(7); st.paragraph_format.line_spacing = 1.18
    for name, size, col, before in [('Heading 1',17,NAVY,6), ('Heading 2',12.5,TEAL,12)]:
        h = d.styles[name]; h.font.name='Manrope'; h.font.size=Pt(size); h.font.color.rgb=col; h.font.bold=True
        rf = h.element.rPr.rFonts
        for a in ('w:ascii','w:hAnsi','w:cs','w:eastAsia'): rf.set(qn(a),'Manrope')
        for a in ('w:asciiTheme','w:hAnsiTheme','w:cstheme','w:eastAsiaTheme'): rf.attrib.pop(qn(a), None)
        h.paragraph_format.space_before=Pt(before); h.paragraph_format.space_after=Pt(8); h.paragraph_format.keep_with_next=True
    for name in ('List Bullet','List Number','Caption'):
        d.styles[name].font.name='DM Sans'
    c = d.styles['Caption']; c.font.size=Pt(9); c.font.bold=False; c.font.color.rgb=RGBColor(0x53,0x69,0x7C); c.font.italic=False

    def runs(par, text):
        for i, bit in enumerate(re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*)', text)):
            if not bit: continue
            if bit.startswith('**'): par.add_run(bit[2:-2]).bold = True
            elif bit.startswith('*'): par.add_run(bit[1:-1]).italic = True
            else: par.add_run(bit)
        return par
    def P(text, **kw):
        par = runs(d.add_paragraph(style=kw.get('style')), text); return par
    def B(items, style='List Bullet'):
        for i in items: P(i, style=style)
    pages = {}
    def H1(text, new_page=True):
        h = d.add_heading(text, 1); h.paragraph_format.page_break_before = new_page
    def H2(text): d.add_heading(text, 2)
    counters = {'fig':0, 'tab':0}
    def FIG(file, caption, note, width=16.2):
        counters['fig'] += 1
        par = d.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER; par.paragraph_format.keep_with_next = True
        par.paragraph_format.line_spacing = 1.0
        par.add_run().add_picture(str(ROOT/'outputs/charts'/f'{file}.png'), width=Cm(width))
        P(f"**Figure {counters['fig']}.** {caption} *Interpretation:* {note}", style='Caption')
    def shade(cell, fill):
        tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement('w:shd'); sh.set(qn('w:val'),'clear'); sh.set(qn('w:fill'),fill); tcPr.append(sh)
    def TABLE(caption, header, rows, widths, note=None):
        counters['tab'] += 1
        cap = P(f"**Table {counters['tab']}.** {caption}", style='Caption'); cap.paragraph_format.keep_with_next = True
        t = d.add_table(rows=1+len(rows), cols=len(header)); t.style='Light List Accent 1'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
        t.style = d.styles['Table Grid']; t.autofit = False
        for gc, w in zip(t._tbl.tblGrid.findall(qn('w:gridCol')), widths): gc.set(qn('w:w'), str(int(w*567)))
        for i,row in enumerate([header]+rows):
            tr = t.rows[i]._tr.get_or_add_trPr(); cs = OxmlElement('w:cantSplit'); tr.append(cs)
            if i == 0: th = OxmlElement('w:tblHeader'); tr.append(th)
            for j,val in enumerate(row):
                cell = t.cell(i,j); cell.width = Cm(widths[j]); cell.text=''
                par = cell.paragraphs[0]; par.paragraph_format.space_after=Pt(0); par.paragraph_format.line_spacing=1.0
                if i < len(rows) and len(rows) <= 24: par.paragraph_format.keep_with_next = True
                run = par.add_run(str(val)); run.font.size = Pt(8.8)
                if j: par.alignment = WD_ALIGN_PARAGRAPH.CENTER
                if i == 0: run.bold=True; run.font.color.rgb = RGBColor(255,255,255); shade(cell,'10263F')
                elif i % 2 == 0: shade(cell,'F0F5F7')
        if note: n = P(note, style='Caption')
        else: d.add_paragraph().paragraph_format.space_after=Pt(0)

    # header/footer
    hp = s.header.paragraphs[0]; hp.text = 'Paul T. Tavershima | Data & Insight  ·  Project 01'; hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hp.runs[0].font.size = Pt(8.5); hp.runs[0].font.color.rgb = RGBColor(0x53,0x69,0x7C)
    fp = s.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fld = OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE'); r = OxmlElement('w:r'); t_ = OxmlElement('w:t'); t_.text='1'; r.append(t_); fld.append(r); fp._p.append(fld)

    # ---------- title page
    def line(text, size, color=NAVY, bold=False, after=10, font='DM Sans'):
        par = d.add_paragraph(); par.paragraph_format.space_after=Pt(after)
        run = par.add_run(text); run.font.size=Pt(size); run.font.color.rgb=color; run.bold=bold; run.font.name=font
    line('', 40, after=60)
    line('DATA ANALYTICS PORTFOLIO · PROJECT 01', 10, TEAL, True, 14)
    line('Understanding Mathematics Achievement', 30, NAVY, True, 6, 'Manrope')
    line('Student, Family and School Factors', 18, TEAL, False, 36, 'Manrope')
    line('Paul T. Tavershima', 15, NAVY, True, 2)
    line('Data & Insight — Turning data into insight. Insight into action.', 11, after=80)
    line('Research report · December 2026', 11)
    line('Data: UCI Student Performance (Mathematics), 395 students, two Portuguese secondary schools (Cortez, 2008)', 9.5)
    line('https://paul-tavershima.github.io', 9.5, TEAL)

    # ---------- contents
    h = d.add_paragraph(); h.paragraph_format.page_break_before = True
    run = h.add_run('Contents'); run.font.name='Manrope'; run.font.size=Pt(17); run.bold=True; run.font.color.rgb=NAVY
    for title, pg in toc:
        par = d.add_paragraph(); par.paragraph_format.space_after=Pt(5)
        par.paragraph_format.tab_stops.add_tab_stop(Cm(16.3), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        par.add_run(f'{title}\t{pg}')

    # ---------- 1
    H1('1. Executive summary')
    P('This study asks which student, family and school-related factors are associated with differences in final mathematics grades (G3, scored 0–20) among 395 students in two Portuguese secondary schools. It is an observational, exploratory analysis: it identifies associations, not causes.')
    H2('Main findings')
    B(['**Earlier grades carry most of the information.** Second-period grades correlate at *r* = .90 with final grades. Among students below 10 at the first period, 73% finished below 10, against 10% of the rest.',
       '**Past class failures are the strongest background factor** (ρ = −.36). Mean final grade was 11.3 with no past failure and 8.1 with one.',
       '**38 students (9.6%) have a final grade of zero, and all 38 have zero recorded absences**, compared with 77 of 357 (21.6%) other students. The data do not say why.',
       '**The zeros change what other variables appear to show.** Absences are unrelated to final grade across all students (ρ = .02) but negatively related once zeros are set aside (ρ = −.24).',
       f"**Background factors explain a limited share of variation.** An eleven-predictor model accounts for {R['models']['all']['r2']*100:.0f}% of variation in all students and {R['models']['positive']['r2']*100:.0f}% in the positive-grade subset.",
       "**Mother's education is a modest, consistent correlate:** about half a grade point per education level after adjustment."])
    H2('Priority actions')
    B(['Review every student scoring below 10 at the first period, starting with those at 7 or below.',
       'Record a reason code for every zero final grade (sat and scored zero, absent, withdrawn, excluded, or missing) and audit attendance entries.',
       'Follow up students with a past failure with diagnostic mathematics support.',
       'Evaluate school support using baseline and follow-up grades; a cross-sectional comparison cannot show whether it works.'])
    P('These actions follow from patterns in one historical dataset. Their effect on achievement has not been tested here.')

    # ---------- 2
    H1('2. Introduction and research context')
    P('Mathematics achievement shapes access to later study and work. Early mathematics skill is among the strongest predictors of later achievement (Duncan et al., 2007), yet many education systems still struggle to ensure that enrolment translates into learning (World Bank, 2018). Attainment also differs systematically with students’ social background across education systems (OECD, 2023).')
    P('Schools hold information that could help them respond early: prior grades, repetition history, attendance and family context. The practical question is which of these are actually informative, and how far they can be trusted. This project examines that question with a public dataset collected in two Portuguese secondary schools and first analysed by Cortez and Silva (2008), whose focus was prediction with data-mining methods. The present analysis has a different aim: interpretable associations, careful treatment of unusual records, and implications for educators.')
    P('The perspective is that of a mathematics educator. A spreadsheet can treat a zero as just another low number; a teacher knows that a zero may mean several very different things. That distinction is treated here as a research question in its own right.')
    H1('3. Research question and objectives', False)
    P('**Primary question:** What student, family and school-related factors are associated with differences in students’ final mathematics achievement?')
    B(['Examine the distribution and characteristics of final mathematics grades.',
       'Investigate relationships between achievement and selected demographic, family, behavioural and school-related characteristics.',
       'Examine the relationship between earlier performance and final grades.',
       'Investigate unusual observations, particularly zero final grades.',
       'Identify patterns that may inform student support, instruction, school intervention and research.',
       'Demonstrate how statistical analysis can support evidence-informed educational decisions.'], 'List Number')

    # ---------- 4
    H1('4. Dataset description and provenance')
    P('The *Student Performance* dataset (Cortez, 2008) was donated to the UCI Machine Learning Repository and is licensed under Creative Commons Attribution 4.0 (CC BY 4.0). It combines school reports and questionnaires from two Portuguese secondary schools, Gabriel Pereira (GP) and Mousinho da Silveira (MS). This study uses only the Mathematics file, *student-mat.csv*. The Portuguese-language file is a different subject sample and is not used.')
    TABLE('Dataset at a glance', ['Property','Value'], [
        ['Observations','395 students'], ['Variables','33 (30 background attributes and 3 grades)'], ['Outcome','G3, final grade, 0–20'],
        ['Schools','GP: 349 students; MS: 46 students'], ['Missing values','0'], ['Exact duplicate rows','0'], ['Out-of-range values','0'],
        ['Licence','CC BY 4.0'], ['DOI','10.24432/C5TG7T'], ['Access date','15 December 2026']], [5,11])
    P('**Provenance limitation.** The UCI host could not be reached from the analysis environment. The file was obtained from public GitHub mirrors; semicolon- and comma-delimited mirror copies contained identical values, and the row count, column count, coding and documented ranges agree with the official description. It was not compared byte-for-byte with a fresh UCI download. The repository records a checksum so that this can be done.')
    P('Two differences from the documentation were noted: *failures* reaches a maximum of 3, although the coding note allows 4, and *absences* reaches 75 against a documented maximum of 93. Neither affects the analysis. The full data dictionary is in Appendix A.')

    # ---------- 5
    H1('5. Theoretical and literature foundation')
    H2('5.1 An ecological view')
    P('Bronfenbrenner’s (1977) ecological account places development within nested settings: the individual, the immediate environments of family and school, the links between them, and wider social conditions. It discourages single-cause explanations of achievement. In this dataset, age, sex, study habits and past failures describe the individual; parental education, jobs and support describe the family; school, school support and classes describe the school setting; and home address gives a coarse indication of wider context. The data do not measure interactions among these settings well, so the framework guides variable selection rather than being tested.')
    H2('5.2 Family and socioeconomic influences')
    P('Meta-analytic evidence shows a medium to strong association between socioeconomic status and achievement, larger when measured between schools than between students (Sirin, 2005). Parental involvement has a small to moderate association with achievement, with parental aspirations mattering more than home supervision (Fan & Chen, 2001). This dataset has no income measure, so parental education and occupation serve only as partial proxies.')
    H2('5.3 Engagement and learning behaviour')
    P('Engagement has behavioural, emotional and cognitive dimensions (Fredricks et al., 2004). Study time and absences touch only the behavioural dimension. Attendance is strongly related to grades in college samples (Credé et al., 2010), and course failure and attendance are central indicators of whether secondary students remain on track to graduate (Allensworth & Easton, 2007). These findings come from other settings and are motivation for examining such indicators, not evidence about these two schools.')
    H2('5.4 School support and learning environments')
    P('Experimental research finds that structured tutoring has substantial positive effects, a pooled 0.37 standard deviations across preK–12 studies (Nickow et al., 2020). Observational data can show the opposite pattern, because support is often given to students who are already struggling. This selection process, sometimes called confounding by indication, is central to reading the school-support results below. The dataset’s yes/no indicator records nothing about the content, intensity or timing of support.')
    H2('5.5 Grades and mathematical understanding')
    P('A grade is a record produced by a particular assessment under particular conditions. Validity concerns whether the inferences drawn from a score are justified (Messick, 1995). Scores can also fail to reflect proficiency when examinees do not engage, particularly in low-stakes testing (Wise & DeMars, 2005). G3 is therefore treated as *recorded final achievement*, not as a complete measure of mathematical understanding. A zero in particular should not be read as zero knowledge.')
    H2('5.6 Statistical foundations')
    B(['**Correlation** describes how two variables move together; Pearson’s *r* measures linear and Spearman’s ρ monotonic association.',
       '**Confounding** occurs when a third factor is related to both the predictor and the outcome. **Selection bias** arises when who appears in a group, or who receives something, is not random.',
       '**Regression** estimates the association of each predictor with the outcome holding the others in the model constant. It does not remove confounding by unmeasured factors.',
       '**Statistical significance** indicates how compatible the data are with no association under the model; it does not measure importance (Wasserstein & Lazar, 2016). **Effect sizes** and confidence intervals describe magnitude and uncertainty.',
       '**Association is not causation.** Nothing in this cross-sectional, observational design can show that changing a factor would change a grade.'])

    # ---------- 7
    H1('6. Data preparation and methodology')
    H2('6.1 Preparation')
    P('The raw file was kept unchanged. Types, missing values, duplicates and documented ranges were checked. No observation was removed or altered. A working copy added two indicators: *zero_final* (G3 = 0) and *below_10* (G3 < 10, the pass threshold on the Portuguese 0–20 scale; Eurydice, n.d.).')
    H2('6.2 Analysis plan')
    TABLE('Methods and why they were chosen', ['Question','Method','Reason'], [
        ['Ordinal or skewed predictor vs G3','Spearman ρ, 95% CI','Monotonic association; robust to skew'],
        ['Two-group difference','Welch t, Hedges g; Mann–Whitney check','Unequal sizes and variances'],
        ['Several groups','Kruskal–Wallis, ε²','No normality assumption'],
        ['Earlier vs final grade','Pearson r; OLS (HC3)','Linear relation between same-scale scores'],
        ['Zero vs positive group','χ² or Fisher, Cramér’s V; Mann–Whitney','Categorical and ordinal profiles; small group'],
        ['Adjusted background associations','OLS with HC3 errors','Interpretable; robust to unequal variance'],
        ['Many simultaneous tests','Benjamini–Hochberg q-values','Controls false discovery rate']], [5.2,5.4,5.4])
    P('Every main result is reported for all 395 students and again for the 357 with a positive final grade. The second set is a **sensitivity analysis**. It is a selected group and is not representative of all students. Multiple-testing corrections were applied within each sample (Benjamini & Hochberg, 1995). HC3 standard errors follow Long and Ervin (2000). Analysis used Python with pandas, SciPy, statsmodels, scikit-learn and Matplotlib.')
    H2('6.3 Regression specification')
    P('Predictors were chosen before fitting, on theoretical grounds, to keep the model small: sex, age, address, school, mother’s education, family support, study time, past failures, school support, going out and absences. Father’s education was omitted to avoid duplicating mother’s education, and alcohol use to avoid overlap with going out. The choice followed initial exploration of the data, so it was not pre-registered. Binary variables were dummy coded; ordinal variables were entered as linear scores. G1 and G2 were deliberately excluded and analysed in a separate progression model. Because G3 is bounded between 0 and 20 and has a mass at zero, a linear model is an approximation; predictions and residuals were examined accordingly.')

    # ---------- 8
    H1('7. Exploratory data analysis')
    H2('7.1 Final grades')
    ds = T('T03_descriptives').set_index('variable')
    rows = []
    for v,l in [('G1','G1'),('G2','G2'),('G3','G3'),('G3 (positive only)','G3, positive only'),('absences','Absences'),('age','Age')]:
        r = ds.loc[v]; rows.append([l, int(r.n), f1(r['mean']), f1(r['median']), f1(r['mode']), f2(r.sd), f1(r.variance), f'{r["min"]:.0f}–{r["max"]:.0f}', f'{r.Q1:.0f}–{r.Q3:.0f} ({r.IQR:.0f})', f2(r['skew'])])
    TABLE('Descriptive statistics', ['Variable','n','Mean','Median','Mode','SD','Var.','Range','Q1–Q3 (IQR)','Skew'], rows, [3,1,1.3,1.4,1.3,1.3,1.4,1.5,2.2,1.3])
    P('The mean final grade was 10.4 (SD 4.6), median 11. One third of students (130, 32.9%) scored below 10. Negative skew (−0.73) comes largely from the zeros; among positive grades the distribution is close to symmetric (skew 0.21).')
    FIG('F01_g3_distribution','Distribution of final grades.','A separate spike at zero, with no grades of 1–3, shows that zeros are not simply the tail of the distribution.', 14.5)
    H2('7.2 Progression across periods')
    P('Mean grades for the whole cohort fell slightly from G1 (10.9) to G2 (10.7) to G3 (10.4). This decline is produced by the students who ended on zero. Among the other 357, means rose slightly: 11.3, 11.4 and 11.5.')
    FIG('F02_grade_periods','Grade distributions in the three periods.','The number of zeros rises from none at G1 to 13 at G2 and 38 at G3.', 14.5)
    FIG('F03_progression_by_zero','Mean grade by period for zero and positive final-grade groups.','The zero group averaged 7.5 at G1, nearly four points below other students.', 14)
    H2('7.3 Demographic factors')
    P('Male students averaged 10.9 and female students 10.0; urban students 10.7 and rural students 9.5; GP students 10.5 and MS students 9.8. These gaps are small relative to the spread of grades. Age was weakly and negatively associated with G3 (ρ = −.17), which may partly reflect grade repetition.')
    FIG('F05_demographic','Final grade by sex, address and school.','Intervals overlap substantially for sex and school.')
    H2('7.4 Family factors')
    P("Mean grade rose with mother’s education, from 8.7 (primary, level 1) to 11.8 (higher, level 4). Father’s education showed a weaker gradient. Mother’s occupation was associated with grades, with health-sector jobs highest (12.1) and at-home lowest (9.2). Family size, parents’ cohabitation status, guardian, family support and family relationship quality showed no clear association.")
    FIG('F06_family','Final grade by parental education and family support.','The education gradient is visible in both samples; level 0 has only two or three students.')
    H2('7.5 Behavioural factors')
    P('Past failures showed the steepest gradient. Frequent going out and, among positive grades, weekend alcohol use and absences were associated with lower grades. Study time showed only a weak positive gradient: students reporting more than five hours a week averaged about one point more than those reporting less.')
    FIG('F07_behaviour','Final grade by past failures, study time and going out.','Past failures separate students far more than study time does.')
    H2('7.6 School-related factors')
    P('Students receiving school support averaged 9.4 against 10.6 for others (9.6 against 11.8 among positive grades). This is what would be expected if support is targeted at weaker students. Paid classes, extracurricular activities and nursery attendance showed little relationship. Home internet (10.6 vs 9.4) and intention to enter higher education (10.6 vs 6.8, though only 20 students said no) were associated with higher grades.')
    FIG('F08_school','Final grade by school support, paid classes and higher-education intention.','Lower grades among supported students reflect who receives support and cannot be read as an effect of support.')

    # ---------- 9
    H1('8. Statistical analysis and results')
    H2('8.1 Bivariate associations')
    t = T('T06_bivariate_tests')
    names = {'failures':'Past failures','Medu':"Mother's education",'age':'Age','Fedu':"Father's education",'goout':'Going out','higher':'Wants higher education','Mjob':"Mother's job",
             'romantic':'Romantic relationship','Dalc':'Workday alcohol','traveltime':'Travel time','schoolsup':'School support','address':'Urban address','studytime':'Study time','paid':'Paid classes',
             'absences':'Absences','Walc':'Weekend alcohol','internet':'Home internet','sex':'Male'}
    pick = ['failures','Medu','higher','age','Fedu','goout','Mjob','romantic','Dalc','traveltime','schoolsup','address','studytime','paid','internet','sex','Walc','absences']
    rows = []
    for v in pick:
        a = t[(t['sample']=='all')&(t.variable==v)].iloc[0]; b = t[(t['sample']=='positive')&(t.variable==v)].iloc[0]
        sym = {'rho':'ρ','Hedges g':'g','epsilon_sq':'ε²'}[a.effect_name]
        stat = {'Spearman':'ρ','Welch t':'t','Kruskal-Wallis':'H'}[a.method]
        ci = f' [{f2(a.ci_low)}, {f2(a.ci_high)}]' if pd.notna(a.ci_low) else ''
        rows.append([names[v], f'{stat} = {f2(a.statistic)}', p3(a.p), p3(a.q_BH), f'{sym} = {f2(a.effect)}{ci}', f'{f2(b.effect)}', p3(b.q_BH)])
    TABLE('Selected bivariate tests: all students, with positive-grade sensitivity', ['Factor','Statistic','p','q','Effect [95% CI]','Positive: effect','Positive: q'], rows, [3.6,2.3,1.3,1.3,4.1,1.8,1.6],
          'All 30 predictors are reported in outputs/tables/T06_bivariate_tests.csv. Hypothesis for each row: no association with G3. g is the second level minus the reference level.')
    P('After correction, past failures, parental education, age, going out, higher-education intention, mother’s job, romantic relationship, workday alcohol and travel time met the 5% false-discovery threshold in the full sample. Most of these effects are small (|ρ| < .25). The mean difference for higher-education intention is large (g = 0.84) but rests on only 20 students who did not intend to continue.')
    FIG('F10_spearman','Rank correlations with final grade in both samples.','Absences is the clearest case where including zeros changes the conclusion.', 14.5)
    H2('8.2 Earlier performance')
    c = T('T07_earlier_grade_correlations')
    TABLE('Correlation of earlier grades with final grade', ['Sample','Earlier grade','n','Pearson r [95% CI]','Spearman ρ','p'],
          [['All' if r['sample']=='all' else 'Positive G3', r.variable, r.n, f'{f2(r.pearson_r)} [{f2(r.ci_low)}, {f2(r.ci_high)}]', f2(r.spearman_rho), p3(r.p)] for _,r in c.iterrows()], [2.8,2.6,1.4,4.6,2.4,1.6])
    pm = T('T08_progression_models'); rows=[]
    for (sm_,m),g in pm.groupby(['sample','model'], sort=False):
        co = '; '.join(f'{x.term} {f2(x.coef)}' for _,x in g.iterrows() if x.term!='Intercept')
        rows.append(['All' if sm_=='all' else 'Positive G3', m.replace('~','on'), co, f2(g.r2.iloc[0]), f2(g.rmse.iloc[0])])
    TABLE('Academic progression models (HC3)', ['Sample','Model','Slopes','R²','RMSE (points)'], rows, [2.6,3.6,5,1.6,2.6])
    P('G1 and G2 together account for 82% of the variation in final grades (93% among positive grades). G2 is the stronger of the two, and once it is known G1 adds little. G1 is nevertheless valuable because it is available earlier. These high values reflect repeated measurement of the same achievement in the same course; they do not explain *why* students differ.')
    FIG('F04_g2_vs_g3','Second-period against final grade.','Positive grades lie close to the diagonal; zeros depart from it, including from G2 scores as high as 10.', 10.5)
    H2('8.3 Background-factor regression')
    reg = T('T09_background_regression')
    lab={'C(school)[T.MS]':'School MS (vs GP)','C(sex)[T.M]':'Male','C(address)[T.U]':'Urban','C(famsup)[T.yes]':'Family support','C(schoolsup)[T.yes]':'School support','age':'Age','Medu':"Mother's education",'studytime':'Study time','failures':'Past failures','goout':'Going out','absences':'Absences'}
    rows=[]
    for k,l in lab.items():
        a=reg[(reg['sample']=='all')&(reg.term==k)].iloc[0]; b=reg[(reg['sample']=='positive')&(reg.term==k)].iloc[0]
        rows.append([l, f'{f2(a.coef)} [{f2(a.ci_low)}, {f2(a.ci_high)}]', p3(a.p), f'{f2(b.coef)} [{f2(b.ci_low)}, {f2(b.ci_high)}]', p3(b.p)])
    m=R['models']
    TABLE('OLS regression of G3 on background factors (unstandardised coefficients, HC3 95% CI)', ['Predictor','All students b [95% CI]','p','Positive G3 b [95% CI]','p'], rows, [3.8,4.6,1.5,4.6,1.5],
          f"All: n = 395, R² = {f2(m['all']['r2'])}, adjusted R² = {f2(m['all']['adj'])}. Positive: n = 357, R² = {f2(m['positive']['r2'])}, adjusted R² = {f2(m['positive']['adj'])}.")
    P('In the full sample, each past failure was associated with 1.8 fewer points and each level of mother’s education with 0.5 more, holding the other predictors constant. Male students scored 1.2 points higher and frequent going out was associated with slightly lower grades. In the positive-grade subset the school-support association became larger (−2.1 points) and absences became clearly negative (−0.06 points per absence, or about 0.6 points per ten absences). The sex difference shrank and was no longer distinguishable from zero.')
    FIG('F11_regression_coefficients','Adjusted associations with final grade.','Past failures, mother’s education and going out keep their direction in both samples; sex, school and absences are sensitive to the zeros.', 15)
    H2('8.4 Assumptions and diagnostics')
    dg=R['diagnostics']
    P(f"Variance inflation factors were low (maximum {R['vif_max']:.2f}), so multicollinearity is not a concern. In the full sample the Breusch–Pagan test indicated unequal residual variance (p = {p3(dg['all']['breusch_pagan_p'])}) and residuals were clearly non-normal, driven by the zeros. HC3 errors address the former, not the misspecification created by a mass at zero. In the positive subset neither test indicated a problem (p = {p3(dg['positive']['breusch_pagan_p'])} and {p3(dg['positive']['jarque_bera_p'])}). Repeated ten-fold cross-validation gave out-of-sample R² of {f2(dg['all']['cv_r2'])} (all) and {f2(dg['positive']['cv_r2'])} (positive), so in-sample R² somewhat overstates how well the model would do with new students. Fitted values stayed within the 0–20 range, but the linear form remains an approximation for a bounded outcome.")
    FIG('F12_residual_diagnostics','Residual plots for both regression fits.','The diagonal band in the upper left panel is the zero-grade students, whom the model cannot accommodate.', 13.5)

    # ---------- 10
    H1('9. Investigation of zero-grade observations')
    H2('9.1 What is recorded')
    P('Thirty-eight students (9.6%) have G3 = 0. All have G1 above zero; 25 also have G2 above zero and 13 have G2 = 0. Every one of the 13 students with a zero at G2 also has a zero at G3. No student scored between 1 and 3 in G3.')
    H2('9.2 The zero-absence pattern')
    P('All 38 have zero recorded absences. Among the 357 students with positive final grades, 77 (21.6%) have zero absences. A difference this large is very unlikely to be chance (Fisher’s exact test, p < .001). It is surprising, because students in academic difficulty would not ordinarily be expected to have perfect attendance. Several explanations are possible: attendance may not have been recorded after a student stopped attending or changed status; zero may be a default entry; or some students may in fact have attended fully. **The data cannot distinguish these.**')
    FIG('F09_absences','Absences and final grade with and without zero grades.','The stack of points at the origin offsets the downward trend seen among other students.', 15)
    H2('9.3 Comparison with other students')
    pr = T('T12_zero_grade_profile')
    def share(v,level): x=pr[(pr.variable==v)&(pr.level.astype(str)==level)].iloc[0]; return x
    rows=[]
    for v,level,l in [('G1','mean','G1, mean'),('G2','mean','G2, mean'),('failures','mean','Past failures, mean'),('Medu','mean',"Mother's education, mean level"),('age','mean','Age, mean'),('absences','mean','Absences, mean'),
                     ('paid','yes','Paid classes, % yes'),('higher','yes','Wants higher education, % yes'),('romantic','yes','Romantic relationship, % yes'),('schoolsup','yes','School support, % yes'),('famsup','yes','Family support, % yes'),('sex','F','Female, %'),('address','R','Rural, %'),('school','GP','School GP, %')]:
        x=share(v,level); rows.append([l, f1(x.zero_pct), f1(x.positive_pct), p3(x.p), p3(x.q_BH), f2(x.effect)])
    TABLE('Profile of zero-grade students against all others', ['Characteristic','Zero (n=38)','Positive (n=357)','p','q','Effect'], rows, [5.4,2.2,2.6,1.6,1.6,1.6],
          'Effect: rank-biserial r for means; Cramér’s V for percentages. p and q for percentage rows test the whole variable.')
    P('The zero group had lower earlier grades, more past failures and lower mother’s education on average, and was less likely to take paid classes or intend to enter higher education. Only one of the 38 received school support, against 14% of others (p = .043, q = .139); this is too uncertain to support a conclusion but merits checking. No clear differences appeared by sex, address, school or family support.')
    H2('9.4 What earlier grades add')
    bands=T('T13_zero_rate_by_G1')
    TABLE('Zero final grade by first-period grade band', ['G1 band','Students','Zero at G3','Rate'], [[b.band, b['size'], b['sum'], f"{100*b['mean']:.1f}%"] for _,b in bands.iterrows()], [4,3,3,3])
    P('The zero rate falls from about one in three among students with G1 of 7 or below to none among those with 14 or more. Thirty-one of the 38 (82%) were below 10 at G1. An exploratory logistic model gave an odds ratio of 0.63 (95% CI 0.53–0.75) for each additional G1 point; failures and age added little once G1 was known. Still, most low-G1 students did *not* end on zero, and a few zeros came from students who had passed an earlier period.')
    H2('9.5 Sensitivity of the main findings')
    TABLE('How conclusions change when zeros are excluded', ['Finding','All 395','Positive 357','Reading'], [
        ['G2–G3 correlation','.90','.97','Stable, stronger'], ['Past failures (ρ)','−.36','−.30','Stable'], ["Mother's education (ρ)",'.23','.19','Stable'],
        ['Absences (ρ)','.02','−.24','Changes'], ['School support (adjusted points)','−1.17','−2.12','Larger'], ['Male (adjusted points)','1.17','0.49','Weakens'], ['Background model R²','.20','.25','Modestly higher']], [5.6,2.6,2.8,3.6])
    H2('9.6 Established, suggested and unknown')
    B(['**Established:** 38 recorded zeros; all with zero recorded absences; lower earlier grades on average.',
       '**Suggested:** many of these students were already struggling, and the zero may often mark a different event from a very low examination score.',
       '**Unknown:** whether students sat the assessment, withdrew, transferred, were excluded or were ill; how absences were recorded; how much effort they made.',
       '**Needed:** assessment attendance, a reason code for each zero, withdrawal dates, dated attendance records and teacher notes.'])
    P('A zero is **not** evidence that a student made no effort or did not attend. These cases are a reason to investigate, not a conclusion.')

    # ---------- 11
    H1('10. Interpretation and discussion')
    H2('Which factors are most strongly related to final grades?')
    P('Earlier grades, by a wide margin. Among background factors, past failures come first, followed at a distance by parental (especially maternal) education, age, going out and higher-education intention. These are broadly consistent with the importance of prior skill (Duncan et al., 2007) and course failure (Allensworth & Easton, 2007) in other settings.')
    H2('Which relationships are weak or uncertain?')
    P('Family size, parents’ cohabitation status, guardian, family support, extracurricular activities, nursery attendance, free time, health and school attended showed little or no association. Absence of evidence in a sample of this size is not evidence of no relationship, particularly for MS (46 students). Sex and address differences are small and, for sex, sensitive to the zeros.')
    H2('Family and school influences')
    P('The maternal-education gradient is consistent in direction with the wider literature (Sirin, 2005), although its size here is modest and education is only one part of socioeconomic status. The negative coefficients for school support and family support most plausibly reflect help being mobilised in response to difficulty. They should not be read as harm. Because all students come from two schools, nothing can be said about how schools in general differ.')
    H2('Previous performance')
    P('The strength of G1 and G2 has a practical meaning: information that predicts the final outcome is already in the teacher’s markbook early in the course. In this cohort, 73% of the 142 students below 10 at G1 finished below 10, compared with 10% of the 253 others, and this group contained 80% of all students who finished below 10. This simple rule was identified after looking at the data and needs testing on another cohort before use.')
    H2('Lessons from the zeros')
    P('Data quality and meaning come before modelling. An analyst who left the zeros unexamined would report that absence does not matter. One who deleted them would lose the students most in need of attention. Reporting both, with the reason for the difference, avoids either error.')

    # ---------- 12
    H1('11. Educational implications and recommendations')
    P('Each recommendation is linked to a finding. Those marked *to be tested* go beyond what this dataset can show.')
    TABLE('Recommendations by audience', ['Audience','Recommendation','Evidence here','Status'], [
        ['Mathematics teachers','After the first period, run a short diagnostic with each student below 10 to locate specific gaps; prioritise those at 7 or below.','73% of G1<10 finished below 10; 90% of G1≤7','Pattern supported; benefit to be tested'],
        ['Mathematics teachers','Revisit prerequisite topics with students who have failed before, rather than relying on extra study time alone.','Failures ρ = −.36; study time ρ = .11','To be tested'],
        ['School leaders','Require a reason code for every zero and keep it separate from a mark of zero in analysis and reporting.','38 zeros with no recorded explanation','Supported by data gap'],
        ['School leaders','Audit attendance records for students with zero or missing results.','38/38 had zero absences','Supported by data gap'],
        ['Student support and guidance','Hold a check-in when a student’s G2 drops to zero or falls sharply; ask what has happened before prescribing support.','All 13 G2 zeros stayed zero at G3','Pattern supported; response to be tested'],
        ['Student support and guidance','Record the type, start date and intensity of school support and compare each student’s grades before and after.','Support recipients scored lower, likely by selection','Needed to evaluate'],
        ['Researchers and policymakers','Collect reason codes, earlier attainment, income measures and dated attendance across many schools before drawing policy conclusions.','Two schools; background R² = .20','Research priority']], [3,6.4,3.9,2.7])
    P('The first-period flag should be used to offer help, never to label or stream students. About one in four students flagged this way still reached 10 or more.')

    # ---------- 13
    H1('12. Limitations', False)
    B(['**Scope:** two Portuguese secondary schools, data published in 2008. Results should not be generalised to other schools, countries or current cohorts.',
       '**Design:** observational and cross-sectional; no causal conclusions.',
       '**Measurement:** many variables are self-reported, coarse ordinal or yes/no. There is no income or classroom-quality measure.',
       '**Outcome:** grades are an imperfect measure of mathematical understanding; zeros have unknown meaning.',
       '**Modelling:** linear regression approximates a bounded outcome with a mass at zero; students are nested in only two schools, too few for multilevel modelling.',
       '**Exploration:** many comparisons were made; predictor selection was theory-led but not pre-registered. Small groups give imprecise estimates.',
       '**Provenance:** the file came from public mirrors and was not compared byte-for-byte with the UCI original.'])
    H1('13. Conclusion', False)
    P('Final mathematics grades in these two schools are most closely tied to students’ own earlier performance and history of failure. Family and behavioural factors show real but modest associations, and together leave most variation unexplained. The 38 zero grades are the most consequential feature of the data: they are bound up with an unexplained zero-absence pattern, they alter the apparent role of absences, and they concern students who often showed difficulty early. The practical priority is to act on early attainment signals while recording *why* results are missing or zero. The research priority is to find out what those zeros mean.')

    # ---------- 15
    H1('14. References')
    for _,txt,_b in REFS:
        par=P(txt); par.paragraph_format.left_indent=Cm(1.1); par.paragraph_format.first_line_indent=Cm(-1.1)

    # ---------- 16
    H1('15. Appendices')
    H2('Appendix A. Data dictionary')
    dd=pd.read_csv(ROOT/'data/data_dictionary.csv')
    TABLE('All 33 variables', ['Variable','Group','Description','Values'], [[r.variable,r.group,r.description,r['values']] for _,r in dd.iterrows()], [2.2,2.6,4.6,6.6])
    H2('Appendix B. Frequencies of categorical variables')
    fq=T('T04_frequencies'); fq=fq[fq.variable.isin(['school','sex','address','famsize','Pstatus','schoolsup','famsup','paid','activities','nursery','higher','internet','romantic','Mjob','Fjob','reason','guardian'])]
    rows=[[v, '; '.join(f'{r.level}: {r.n} ({r.percent}%)' for _,r in g.iterrows())] for v,g in fq.groupby('variable',sort=False)]
    TABLE('Counts and percentages, n = 395', ['Variable','Levels: n (%)'], rows, [3,13])
    H2('Appendix C. Multicollinearity and reproducibility')
    v=T('T10_vif'); TABLE('Variance inflation factors (full sample)', ['Term','VIF'], [[lab.get(r.term,r.term), f2(r.VIF)] for _,r in v.iterrows()], [8,3])
    P('Run the three notebooks in order, then the scripts in *scripts/*. Dependencies are listed in *requirements.txt*. Cross-validation uses random seed 42. Notebooks, tables and charts are published at https://github.com/paul-tavershima/paul-tavershima.github.io/tree/main/project-01-mathematics-achievement')
    out = ROOT/'report/mathematics-achievement-report.docx'
    d.core_properties.title = TITLE; d.core_properties.author = 'Paul T. Tavershima'
    d.save(out)
    subprocess.run(['soffice','--headless','--convert-to','pdf','--outdir',str(out.parent),str(out)], check=True, capture_output=True)
    return out.with_suffix('.pdf')

HEADS = ['1. Executive summary','2. Introduction and research context','3. Research question and objectives','4. Dataset description and provenance','5. Theoretical and literature foundation',
 '6. Data preparation and methodology','7. Exploratory data analysis','8. Statistical analysis and results','9. Investigation of zero-grade observations','10. Interpretation and discussion',
 '11. Educational implications and recommendations','12. Limitations','13. Conclusion','14. References','15. Appendices']
pdf = build([(h, 0) for h in HEADS])
texts = [' '.join((p.extract_text() or '').split()) for p in PdfReader(pdf).pages]
toc = [(h, next(i+1 for i,t in enumerate(texts) if i >= 2 and h in t)) for h in HEADS]
pdf = build(toc)
print('pages', len(PdfReader(pdf).pages), toc)
