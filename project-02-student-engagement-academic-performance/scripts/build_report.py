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
import content as C

ROOT = pathlib.Path(__file__).resolve().parent.parent
T = lambda n: pd.read_csv(ROOT/'outputs/tables'/f'{n}.csv')
NAVY, TEAL = RGBColor(0x10,0x26,0x3F), RGBColor(0x0F,0x7D,0x79)
TITLE = C.TITLE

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
    hp = s.header.paragraphs[0]; hp.text = 'Paul T. Tavershima | Data & Insight  ·  Project 02'; hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hp.runs[0].font.size = Pt(8.5); hp.runs[0].font.color.rgb = RGBColor(0x53,0x69,0x7C)
    fp = s.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fld = OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE'); r = OxmlElement('w:r'); t_ = OxmlElement('w:t'); t_.text='1'; r.append(t_); fld.append(r); fp._p.append(fld)

    # ---------- title page
    def line(text, size, color=NAVY, bold=False, after=10, font='DM Sans'):
        par = d.add_paragraph(); par.paragraph_format.space_after=Pt(after)
        run = par.add_run(text); run.font.size=Pt(size); run.font.color.rgb=color; run.bold=bold; run.font.name=font
    line('', 40, after=50)
    line('DATA ANALYTICS PORTFOLIO · PROJECT 02', 10, TEAL, True, 14)
    line('Student Engagement and Academic Performance', 28, NAVY, True, 4, 'Manrope')
    line('Across Educational Stages', 22, NAVY, True, 10, 'Manrope')
    line('Classroom participation, learning-resource usage and academic outcomes in an LMS-supported learning environment', 13, TEAL, False, 30, 'Manrope')
    line('Paul T. Tavershima', 15, NAVY, True, 2)
    line('Data & Insight — Turning data into insight. Insight into action.', 11, after=70)
    line('Research report · December 2026', 11)
    line('Data: xAPI-Edu-Data (Kalboard 360 LMS), 480 records (Amrieh, Hamtini & Aljarah, 2016)', 9.5)
    line('https://paul-tavershima.github.io/project-02-student-engagement-academic-performance/', 9.5, TEAL)

    # ---------- contents
    h = d.add_paragraph(); h.paragraph_format.page_break_before = True
    run = h.add_run('Contents'); run.font.name='Manrope'; run.font.size=Pt(17); run.bold=True; run.font.color.rgb=NAVY
    for title, pg in toc:
        par = d.add_paragraph(); par.paragraph_format.space_after=Pt(5)
        par.paragraph_format.tab_stops.add_tab_stop(Cm(16.3), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        par.add_run(f'{title}\t{pg}')

    FD = {f['id']: f for f in C.FIGS}
    def FIG5(i, width=16.2):
        f = FD[i]; counters['fig'] += 1
        par = d.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER; par.paragraph_format.keep_with_next = True; par.paragraph_format.line_spacing = 1.0
        par.add_run().add_picture(str(ROOT/'outputs/charts'/f"{f['file']}.png"), width=Cm(width))
        c = P(f"**Figure {counters['fig']}. {f['title']}.**", style='Caption'); c.paragraph_format.keep_with_next = True
        for lab, k in [('The question','q'),('How to read it','read'),('What the evidence shows','shows'),('Why it matters','matters'),('What it cannot establish','cannot')]:
            p_ = P(f"**{lab}.** {f[k]}", style='Caption'); p_.paragraph_format.space_after = Pt(2)
        d.add_paragraph().paragraph_format.space_after = Pt(2)
    def pct(x): return f'{x:.0f}%'
    # ---------- 1
    H1('1. Executive summary')
    P('This study asks how students\' classroom participation and learning-management-system (LMS) activity are associated with academic performance across educational stages, and whether the relationships differ between middle-school and high-school students. It analyses 480 student records from the Kalboard 360 LMS (xAPI-Edu-Data). It is observational and descriptive: it reports associations, not causes, and it does not predict individual students.')
    H2('Main findings')
    B(['**Three indicators track performance closely; discussion much less.** Spearman ρ with performance category: resource visits .66, raised hands .65, announcement views .55, discussion .32 (n = 480; 95% CIs in Table 9). Medians for raised hands rise from 10 (Low) to 50 (Medium) to 75 (High).',
       '**Groups overlap.** A randomly chosen High student exceeds a randomly chosen Low student on raised hands 95% of the time, but discussion only 74%, and 46% of Low students reach the High group\'s 25th percentile for discussion. No indicator can classify an individual.',
       '**The relationship looks similar across stages.** For raised hands, resource visits and announcement views no stage difference is supported (Holm-adjusted p = 1.0). Discussion differs (lower level .13, middle school .44, high school .54; Holm p = .003). High school versus middle school is not supported for any indicator (discussion: difference .10, 95% CI −.21 to .34).',
       '**The high-school group is small (n = 33).** Its higher point estimates on some indicators are imprecise and must not be read as stronger relationships.',
       '**Performance categories do not differ clearly by stage** (χ² = 7.10, df 4, p = .131; Cramér\'s V = .086).',
       '**After adjustment,** raised hands (OR 2.20 per SD, 95% CI 1.57–3.09) and resource visits (2.36, 1.66–3.34) retain independent associations; announcement views (1.18) and discussion (1.25) do not. Recorded absence above 7 days is the strongest competing correlate (OR 0.047).',
       '**Mismatched groups are essentially absent on the composite definition:** high engagement with Low performance, none (0 of 480); low engagement with High performance, 1. They appear only under looser definitions, so they are definition-dependent.'])
    H2('What to do with this')
    B(['Treat low recorded activity as a prompt for a conversation, together with attendance, never as a verdict.',
       'Do not read discussion counts as a proxy for learning.',
       'Test any early-warning use on new cohorts before relying on it.'])
    P('These suggestions follow from patterns in one historical dataset. Their effect has not been tested here.')
    # ---------- 2
    H1('2. Introduction')
    P('Learning platforms record activity automatically: logins, resource views, announcements read, discussion posts. Teachers also note participation in class. As schools adopt dashboards that summarise these records, a practical question arises: what do recorded engagement and participation indicators actually tell educators about academic performance, and are they equally informative at different stages of schooling?')
    P('This project examines that question using a publicly available dataset from one LMS-supported learning environment. It was designed for an audience of school leaders, educational technology teams and researchers, with a plain-language path through the evidence and full technical detail in the appendices and notebooks.')
    # ---------- 3
    H1('3. Research problem', False)
    P('Activity data are abundant, but their meaning is uncertain. Counts of clicks and hand-raises are easy to display, yet they are partial and context-dependent indicators of engagement (Fredricks et al., 2004; Henrie et al., 2015). Prior work has shown that LMS activity can relate to outcomes, but that the strength and form of the relationship vary across courses and instructional settings (Macfadyen & Dawson, 2010; Conijn et al., 2017; Gašević et al., 2016). Dashboards that ignore this risk rewarding visible activity, mislabelling students, or overlooking those who learn without leaving a digital trace.')
    P('The problem addressed is therefore twofold: to describe how recorded engagement and performance are related in this dataset, and to be explicit about what such descriptions can and cannot support.')
    # ---------- 4
    H1('4. Research questions and objectives', False)
    P('**Primary question.** ' + C.RQ)
    H2('Sub-questions')
    B(['How do engagement patterns differ across lower-level, middle-school and high-school categories?',
       'Are there observable differences in academic performance across these stages?',
       'Which engagement indicators are most strongly associated with performance?',
       'Are these associations consistent across stages?',
       'Do some students show high engagement but low performance?',
       'Do some students achieve high performance despite relatively low recorded engagement?',
       'What do the patterns suggest for student monitoring, instructional support and the use of LMS data?'], style='List Number')
    H2('Objectives')
    B(['Describe engagement indicators and performance by stage.','Quantify and compare the association of each indicator with performance, overall and by stage, with formal tests where stages are compared.','Identify relative engagement-performance groups using transparent, stage-relative definitions and test their sensitivity.','Examine whether associations persist after accounting for recorded absence and family and context variables.','Translate findings into recommendations that are clearly separated into supported findings, plausible interpretations and matters needing investigation.'])
    # ---------- 5
    H1('5. Theoretical background')
    H2('Multidimensional engagement')
    P('Fredricks, Blumenfeld and Paris (2004) describe engagement as a meta-construct with behavioural, emotional and cognitive components. The four indicators in this dataset capture only behavioural facets: raised hands records classroom participation (observed and, as far as the sources reached indicate, teacher-recorded), whereas resource visits, announcement views and discussion participation are recorded within the platform. They are not interchangeable measures. None directly records effort, interest, or depth of thought, and counts may reflect access, course design or habit rather than engagement. Reviews of technology-mediated learning emphasise this gap between measurable activity and the underlying construct (Henrie et al., 2015).')
    H2('Self-regulated learning')
    P('Self-regulated learners plan, monitor and adjust their learning (Zimmerman, 2002). Regular use of course materials could be one visible trace of such regulation, but the dataset records only the frequency of activity, not its purpose or quality. LMS activity can therefore provide useful but incomplete evidence, and a student who regulates learning offline may appear inactive.')
    H2('Learning analytics, monitoring and formative assessment')
    P('Learning analytics seeks to use digital traces to support decisions about teaching and learning (Siemens & Long, 2011). Early studies showed that LMS variables could flag students at risk (Macfadyen & Dawson, 2010), while later comparisons across courses found that the predictive value of LMS data varies considerably between settings (Conijn et al., 2017) and that instructional conditions shape the relationships (Gašević et al., 2016). Analytics are most useful when combined with formative assessment, in which feedback is based on evidence of what students know and can do (Black & Wiliam, 1998). This study therefore treats activity indicators as prompts for educator questions, and not as measures of learning.')
    # ---------- 6
    H1('6. Dataset and data description')
    P('**Dataset.** xAPI-Edu-Data, created by Elaf Abu Amrieh, Thair Hamtini and Ibrahim Aljarah (University of Jordan) and described in Amrieh et al. (2016). Records were collected from the Kalboard 360 LMS using the Experience API (xAPI). The OpenML catalogue (dataset 43415) lists the data under a CC BY-SA 4.0 licence and a collection date of 26 November 2016; secondary sources describe two semesters. The dataset holds 480 records and 17 columns with no missing values.')
    P('**Provenance disclosure.** The OpenML and Kaggle pages could not be reached from the analysis environment. The file used here was obtained from public GitHub repositories; four independent repositories hold byte-identical copies (SHA-256 49c8c699…a69f). A fifth, trimmed 13-column variant was excluded. **The file has not been compared with the OpenML or Kaggle original and is not claimed to be identical to it.**')
    P('**Variables.** Performance (Class: Low, Medium, High, derived from a final total mark; secondary descriptions give Low 0–69, Medium 70–89, High 90–100); four engagement indicators on a 0–100 scale; educational stage and grade; section; subject (topic); semester; recorded absence (7 days or fewer vs more than 7); gender; nationality and place of birth; and three family variables (responsible parent, parent answering the survey, parent satisfaction). How the four indicators were calculated is not documented in the sources reached, so they are treated as ordinal-quality values and analysed by rank; they are not interpreted as time, quality or amounts of learning.')
    P('**What the data represent.** One institution\'s LMS during one period. The dataset is not nationally representative and does not represent all LMS users. There is no student identifier.')
    c = T('T08_stage_by_class_counts')
    TABLE('Records by educational stage and performance category (verified; n = 480)', ['Stage','Low','Medium','High','Total'], [[{'lowerlevel':'Lower level','MiddleSchool':'Middle school','HighSchool':'High school'}[r.iloc[0]],int(r.L),int(r.M),int(r.H),int(r.L+r.M+r.H)] for _,r in c.iterrows()]+[['All',int(c.L.sum()),int(c.M.sum()),int(c.H.sum()),int(c[['L','M','H']].sum().sum())]], [4.5,2.4,2.4,2.4,2.4])
    # ---------- 7
    H1('7. Data quality assessment')
    P('All checks were run in notebook 01. Findings were recorded in a cleaning log; nothing was removed or reassigned silently.')
    TABLE('Data-quality findings and actions', ['Item','Finding','Action'], [[r['item'], r['finding'], r['action']] for _,r in pd.read_csv(ROOT/'data/cleaning_log.csv').iterrows()], [2.8,7.5,5.8])
    H2('Duplicates')
    P('Two exact duplicate pairs exist (rows repeated at positions 326 and 327: Jordan, French, section G-02, with the same values as rows 322 and 323). With no student ID, they cannot be classified as errors or genuine records. All 480 were kept; a 478-record version tests sensitivity.')
    H2('Stage and grade')
    P('Stage is HighSchool for G-09 to G-12 and MiddleSchool for G-06 to G-08. Lower level holds G-02, G-04 and three G-05 records, plus one G-07 record that conflicts with 100 middle-school G-07 records. The authoritative stage-to-grade mapping could not be verified, so the combination is unusual but not provably invalid. Nothing was reassigned. Four analytical versions were compared:')
    TABLE('Analytical versions', ['Version','Records','Description'], [['A (primary)','480','All records as supplied'],['B','478','Without the two duplicate second copies'],['C','479','Without the conflicting G-07 record'],['D','480','Grades 5 and 7 lower-level records remapped to middle school (lower 195, middle 252, high 33)']], [3,2.2,10.8])
    s=T('T20_sensitivity_correlations')
    TABLE('Overall Spearman ρ across versions', list(s.columns), [[r.iloc[0],r.iloc[1]]+[f'{x:.3f}' for x in r.iloc[2:]] for _,r in s.iterrows()], [5.2,1.6,2.3,2.3,2.4,2.2])
    P('Correlations are unchanged to the second decimal in versions A to C, and version D changes only the lower-level estimates slightly (raised hands .601, discussion .136). The data issues do not affect the main conclusions.')
    # ---------- 8
    H1('8. Methodology')
    P('**Design.** Cross-sectional and observational. **Outcome.** Ordered performance category (Low = 1, Medium = 2, High = 3). **Why rank methods.** The outcome is ordinal and the indicators are bounded, skewed and of undocumented construction, so rank-based methods are preferred.')
    TABLE('Methods and reasons', ['Method','Used for','Why'], [
     ['Wilson 95% intervals','Percentages in small groups','Behave better than the normal approximation for small n'],
     ['Spearman ρ, Bonett–Wright CI','Indicator–performance association','Rank-based; suits an ordinal outcome (Bonett & Wright, 2000)'],
     ['Fisher-z heterogeneity test; bootstrap CIs for differences in ρ (5,000 resamples, seed 42)','Do associations differ by stage?','A larger coefficient is not a difference; formal comparison is required. Holm correction across four indicators'],
     ['Kruskal–Wallis, ε²; Dunn tests with Holm correction','Indicator differences by stage or class','Non-parametric; effect size alongside p'],
     ['Probability of superiority','Overlap between Low and High','Direct measure of how well an indicator separates groups'],
     ['χ² with permutation p; Cramér\'s V','Stage by performance','Small expected counts in the high-school row'],
     ['Percentile composite, stage-relative quartiles','Engagement–performance groups','Transparent; no universal thresholds; seven alternative definitions as sensitivity'],
     ['K-means, silhouette','Is clustering justified?','Checked and rejected: silhouette ≤ .37 for k = 2–5'],
     ['Ordinal (proportional-odds) logistic regression, VIF, bootstrap proportional-odds check, likelihood-ratio interaction tests','Adjusted associations','Ordered outcome (Brant, 1990, motivates checking proportional odds)']], [5.2,4.4,6.5])
    P('P-values are reported with effect sizes and intervals and are not treated as thresholds for importance (Wasserstein & Lazar, 2016). All analyses used Python (pandas, SciPy, statsmodels, scikit-learn) and are reproducible from the notebooks.')
    # ---------- 9
    H1('9. Descriptive results')
    FIG5('F01')
    t=T('T06_engagement_by_stage')
    TABLE('Engagement indicators by stage (mean / median, 0–100) and Kruskal–Wallis tests', ['Indicator','Lower level (n = 199)','Middle school (n = 248)','High school (n = 33)','H','p','ε²'], [[r.iloc[0],r.iloc[1],r.iloc[2],r.iloc[3],f'{r.H:.1f}',p3(r.p),f'{r.epsilon_sq:.3f}'] for _,r in t.iterrows()], [3.2,2.6,2.6,2.4,1.4,1.5,1.4])
    FIG5('F03')
    P('Raised hands differs most by stage, with middle school the most active; high school is not the most active group on any indicator. Differences are small to moderate. Absence is strongly tied to performance: 61% of students with more than 7 absence days are in the Low category (2% High), against 4% Low and 48% High among those with 7 or fewer. The scale of indicators is not comparable across measures, and a higher average does not mean better engagement or learning.')
    # ---------- 10
    H1('10. Engagement and academic performance')
    t=T('T14_engagement_by_class')
    TABLE('Indicators by performance category (mean / median) with Kruskal–Wallis tests', ['Indicator','Low (n = 127)','Medium (n = 211)','High (n = 142)','H','ε²'], [[r.iloc[0],r.iloc[1],r.iloc[2],r.iloc[3],f'{r.H:.0f}',f'{r.epsilon_sq:.2f}'] for _,r in t.iterrows()], [3.6,2.7,2.8,2.7,1.5,1.5], 'All pairwise comparisons (Dunn, Holm-adjusted) are significant. ε² of .32 to .46 are large effects for the first three indicators and moderate for discussion (.10).')
    FIG5('F04')
    o=T('T16_overlap')
    TABLE('Overlap between performance categories', ['Indicator','P(High > Low)','Low students at or above High 25th percentile','High students at or below Low 75th percentile'], [[r.iloc[0],f'{r.iloc[3]:.2f}',f'{r.iloc[4]:.0f}%',f'{r.iloc[5]:.0f}%'] for _,r in o.iterrows()], [4,2.6,4.8,4.7])
    t=T('T12_overall_spearman')
    TABLE('Spearman correlation with performance category (n = 480)', ['Indicator','ρ','95% CI'], [[r.indicator,f'{r.rho:.3f}',f'{r.ci_low:.2f} to {r.ci_high:.2f}'] for _,r in t.iterrows()], [5,3,4], 'These reproduce the preliminary values (.664, .649, .546, .318) from an independent recalculation.')
    FIG5('F05')
    P('**Overlap for teachers.** The overlap means that a given engagement value does not place a student in a performance category. A student with a low raised-hands count may be in any group, though Low is more likely. Class-level patterns should prompt questions, not classifications.')
    # ---------- 11
    H1('11. Educational-stage comparisons')
    FIG5('F02')
    t=T('T17_stage_spearman')
    piv=t.pivot(index='indicator',columns='stage',values='rho'); lo=t.pivot(index='indicator',columns='stage',values='ci_low'); hi=t.pivot(index='indicator',columns='stage',values='ci_high')
    rows=[]
    for ind in ['Raised hands','Resource visits','Announcement views','Discussion']:
        rows.append([ind]+[f'{piv.loc[ind,s]:.2f} ({lo.loc[ind,s]:.2f}–{hi.loc[ind,s]:.2f})' for s in ['Lower level','Middle school','High school']])
    TABLE('Spearman ρ by stage (95% CI)', ['Indicator','Lower level (n = 199)','Middle school (n = 248)','High school (n = 33)'], rows, [4,4.1,4.1,3.9])
    h=T('T18_stage_heterogeneity')
    TABLE('Test of equal ρ across the three stages', ['Indicator','Q (df 2)','p','Holm p'], [[r.indicator,f'{r.Q:.2f}',p3(r.p),p3(r.p_holm)] for _,r in h.iterrows()], [5,3,3,3])
    dd_=T('T19_stage_rho_differences')
    TABLE('Differences in ρ with bootstrap 95% CI', ['Indicator','Comparison','Difference','95% CI'], [[r.indicator,r.comparison,f'{r.rho_diff:.2f}'.replace('-','−'),f'{r.ci_low:.2f} to {r.ci_high:.2f}'.replace('-','−')] for _,r in dd_.iterrows()], [3.6,5.4,2.4,3.8])
    FIG5('F06')
    P('**Answer to the central stage question.** The preliminary suggestion that high-school correlations are stronger is not supported by formal comparison for raised hands, resource visits or announcement views. Only discussion differs, mainly because it is weakly associated in the lower level. The difference between high school and middle school is not supported for any indicator, and the high-school intervals are wide enough to include substantial differences in either direction. The likelihood-ratio tests of indicator by stage interactions agree (raised hands p = .178, resource visits p = .694, announcements p = .064, discussion p = .010), but have low power with 33 high-school records.')
    # ---------- 12
    H1('12. Student engagement and performance profiles')
    P('**Definition.** Within each stage, every indicator is converted to a percentile rank (ties averaged); relative engagement is the mean of the four ranks. The bottom quarter is *low* and the top quarter *high* relative engagement in that stage. Group A is low engagement and Low performance; B high engagement and Low performance; C low engagement and High performance; D high engagement and High performance. The cut-offs are relative positions within each stage, not benchmarks for good or poor engagement, and they must not be applied to individual students.')
    FIG5('F07')
    g=T('T22_groups_by_stage')
    TABLE('Group counts by stage (primary definition)', list(g.columns), [[str(r.iloc[0])]+[int(x) for x in r.iloc[1:]] for _,r in g.iterrows()], [4.5]+[2.2]*(len(g.columns)-1), 'The "-" column holds students who are not in any of the four groups (mid engagement or Medium performance).')
    s=T('T23_group_sensitivity')
    TABLE('Sensitivity of the groups to the definition of engagement', list(s.columns), [[r.iloc[0]]+[int(x) for x in r.iloc[1:]] for _,r in s.iterrows()], [8.2,2,2,2,2], 'Mismatched groups B and C are empty or near-empty on the composite definitions and appear mainly for discussion alone or median splits.')
    pr=T('T25_group_profiles')
    TABLE('Profiles of the groups (medians of indicators; percentages within group)', ['Group','n','Raised hands','Resource visits','Announcements','Discussion','% absent > 7 days'], [[r.group,int(r.n)]+[('–' if pd.isna(x) else f'{x:.0f}') for x in [r['Raised hands'],r['Resource visits'],r['Announcement views'],r['Discussion'],r['pct_absent_gt7']]] for _,r in pr.iterrows()], [1.8,1.4,2.4,2.6,2.6,2.6,2.7])
    P('**Interpretation.** Group A (92 students; 72% of Low performers) is the main group of concern. Of these, 91% have recorded absence above 7 days, so low activity and absence coincide and cannot be separated in this data. Group D (77) is predominantly students with 7 or fewer absence days. Group B, the clearest example of effort not translating to performance, has no members on the composite definition; the possible explanations in the educational literature (difficulty with material, study strategy, feedback gaps, prerequisite gaps) are therefore hypotheses for teacher investigation, not findings. Group C has a single member, so claims about students who succeed despite low recorded activity cannot be made. K-means clustering was not justified: silhouette widths were .365 (k = 2), .299, .297 and .282, which indicate a continuum.')
    # ---------- 13
    H1('13. Adjusted statistical analysis')
    P('Four proportional-odds ordinal logistic models were fitted (n = 480), with indicators standardised so that odds ratios are per standard deviation. M1 contains the four indicators; M3 adds recorded absence; M4 adds gender, semester, stage, parent satisfaction, parent survey and responsible parent. Subject was not included in the primary model to preserve degrees of freedom; a fixed-effects check is in Table 17.')
    m=T('T27_ordinal_models'); m=m[m.model.str.startswith('M4')]
    lab={'raisedhands_z':'Raised hands (per SD)','VisITedResources_z':'Resource visits (per SD)','AnnouncementsView_z':'Announcement views (per SD)','Discussion_z':'Discussion (per SD)'}
    TABLE('Model M4: odds ratios for a higher performance category', ['Term','OR','95% CI','p'], [[lab.get(r.term,r.term),f'{r.OR:.2f}',f'{r.ci_low:.2f}–{r.ci_high:.2f}',p3(r.p)] for _,r in m.iterrows()], [6.2,2.2,3.8,2.2], 'McFadden R² is .33 (M1), .35 (M2), .46 (M3) and .50 (M4). These are in-sample descriptive values and do not measure predictive accuracy.')
    FIG5('F08')
    s=T('T32_adjusted_sensitivity')
    TABLE('Odds ratios per SD under alternative analytical versions of M4', list(s.columns), [[r.iloc[0]]+[f'{x:.2f}' for x in r.iloc[1:]] for _,r in s.iterrows()], [6.6,2.4,2.4,2.4,2.3])
    v=T('T29_vif'); P('**Diagnostics.** Variance inflation factors are all at or below ' + f"{v.VIF.max():.2f}" + ', so multicollinearity is not a concern. A bootstrap check of proportional odds found the assumption questionable for announcement views, responsible-parent and the intercept; other terms were consistent. The conclusions about raised hands and resource visits were unchanged across the alternatives in Table 17.')
    FIG5('F09')
    # ---------- 14
    H1('14. Discussion')
    P('**Answers to the sub-questions.**')
    B(['**Engagement across stages.** Raised hands differs most (middle school highest); resource visits are broadly similar; high school is not the most active stage on any indicator.',
       '**Performance across stages.** Category mixes are statistically indistinguishable (p = .131), though the high-school group is too small to exclude moderate differences.',
       '**Strongest indicators.** Resource visits and raised hands, then announcement views, with discussion weakest. After adjustment only the first two remain clearly associated.',
       '**Consistency across stages.** Broadly consistent for three indicators; discussion is weaker in the lower level.',
       '**High engagement, Low performance.** None on the composite definition (0 of 480); up to 20 records under looser definitions (discussion alone).',
       '**High performance despite low engagement.** One student on the composite definition; up to 18 under looser definitions (median splits).',
       '**Monitoring and LMS data.** See Section 15.'], style='List Number')
    P('**An unexpected finding.** The mismatch groups that motivate many early-warning conversations are almost absent. That may be because recorded activity and the performance label are not independent: raised hands in particular is a teacher-recorded measure, and a teacher\'s recording could reflect the same impressions that underlie performance judgements. The strong correlations should be read with this entanglement in mind.')
    P('**Recorded absence.** Absence is the strongest correlate in the models and overlaps with low engagement. This is a reminder that engagement is only one of the stories, and that its apparent association may partly reflect attendance.')
    P('**Statistical versus practical significance.** The first three indicators separate performance groups with large effects, yet the overlap means practical classification of individuals would be poor. Discussion shows statistically significant but modest association, and its stage difference rests on a lower-level estimate near zero.')
    P('**Relation to earlier work.** The positive relation between LMS activity and outcomes is consistent with earlier studies (Macfadyen & Dawson, 2010; Conijn et al., 2017); the finding that different indicators carry different information is consistent with the caution that one size does not fit all (Gašević et al., 2016). This dataset cannot test whether those findings generalise.')
    # ---------- 15
    H1('15. Educational implications')
    P('Recommendations are labelled by how well the evidence supports them.')
    TABLE('Implications by audience and evidence level', ['Audience','Recommendation','Evidence level'], [
     ['Teachers','Use resource-visit and participation records as prompts for a check-in conversation, combined with attendance and formative assessment, not as a ranking.','Supported: indicators track performance as groups; overlap limits individual use'],
     ['Teachers','Do not treat quiet discussion records as a sign of low learning, especially in the lower level.','Supported: discussion has the weakest, stage-variable association'],
     ['Teachers','Investigate students with low recorded activity and absence together; look for contextual barriers such as access.','Plausible: Group A has 91% recorded absence above 7 days; barriers are not measured'],
     ['Teachers','Where a student is active yet struggling, check understanding, feedback and prerequisite gaps.','Hypothesis: Group B had no members, so this could not be examined'],
     ['School leaders','Review engagement patterns by stage and subject before setting expectations; do not set universal activity targets.','Supported: stage and context differences; no threshold is justified'],
     ['School leaders','If predictive flags are wanted, validate them on separate cohorts and evaluate fairness before use.','Requires investigation: no validation was done'],
     ['LMS teams','Report resource use and participation alongside attendance; de-emphasise raw discussion and announcement counts; label indicators as activity, not learning.','Plausible: adjusted associations for announcements and discussion were not clear'],
     ['Researchers and policymakers','Collect student IDs, dates, indicator definitions and learning-quality measures, so that within-student and longitudinal questions can be answered.','Requires investigation']], [2.9,8,5.2])
    P('The dataset does not show that any teaching strategy or intervention works, and nothing here shows that increasing activity improves learning.')
    # ---------- 16
    H1('16. Limitations')
    B(['**Design.** Observational and cross-sectional; associations only.',
       '**Population.** One LMS and institution over about two semesters. Not nationally representative and not representative of all LMS users.',
       '**Independence.** No student identifier; the same student may appear in several records, so standard errors and intervals are probably too optimistic. No longitudinal inference is possible.',
       '**Small group.** High school has 33 records (8, 14, 11 by performance); estimates are imprecise and differences could be missed.',
       '**Stage and grade.** One conflicting record and ambiguous grade-5 records; the official mapping could not be verified.',
       '**Measurement.** Indicator construction is undocumented; raised hands may not be independent of the performance label; engagement is behavioural only; performance is three coarse bands defined from secondary descriptions.',
       '**Modelling.** Proportional odds is questionable for some terms; R² is in-sample; models are not validated for prediction. Seven alternative group definitions were explored, so group counts are descriptive.',
       '**Provenance.** The file came from public mirrors and was not compared with the original.',
       '**Age.** Data are from about 2016; platforms and practices have changed.'])
    # ---------- 17
    H1('17. Conclusion', False)
    P('In this LMS dataset, recorded resource use and classroom participation are strongly associated with performance category, announcement views moderately, and discussion weakly. The associations look similar across lower-level, middle-school and high-school students, with the exception of discussion, and the small high-school sample prevents any firm claim of stage differences. After adjustment, raised hands and resource visits keep independent associations, but recorded absence is as influential. The pattern of near-empty mismatch groups suggests that, in this dataset, recorded activity and performance move together, which is informative for educators, yet it should not be read as evidence that raising activity would raise learning. The sensible use of such data is to prompt better questions, supported by assessment and context. The next step in this research programme, Project 03, is planned and has not been completed; it will examine a more contemporary context.')
    # ---------- 18
    H1('18. References')
    for _,txt,_b in REFS:
        par=P(txt); par.paragraph_format.left_indent=Cm(1.1); par.paragraph_format.first_line_indent=Cm(-1.1)
    # ---------- 19
    H1('19. Appendices')
    H2('Appendix A. Data dictionary')
    dd=pd.read_csv(ROOT/'data/data_dictionary.csv')
    TABLE('Variables', ['Variable','Group','Description','Values'], [[r.variable,r.group,r.description,r['values']] for _,r in dd.iterrows()], [3,2.6,5.2,5.3])
    H2('Appendix B. Fixed-effects and other model detail')
    P('The full result tables (34 CSV files) are in *outputs/tables/*. Notebooks 01 to 04 reproduce all of them. Dependencies are in *requirements.txt*; bootstrap seed 42.')
    H2('Appendix C. Findings summary chart')
    FIG5('F10')
    P('Project page: https://paul-tavershima.github.io/project-02-student-engagement-academic-performance/')
    out = ROOT/'report/student-engagement-report.docx'
    d.core_properties.title = TITLE; d.core_properties.author = 'Paul T. Tavershima'
    d.save(out)
    subprocess.run(['soffice','--headless','--convert-to','pdf','--outdir',str(out.parent),str(out)], check=True, capture_output=True)
    return out.with_suffix('.pdf')

HEADS = ['1. Executive summary','2. Introduction','3. Research problem','4. Research questions and objectives','5. Theoretical background','6. Dataset and data description','7. Data quality assessment','8. Methodology','9. Descriptive results','10. Engagement and academic performance','11. Educational-stage comparisons','12. Student engagement and performance profiles','13. Adjusted statistical analysis','14. Discussion','15. Educational implications','16. Limitations','17. Conclusion','18. References','19. Appendices']
pdf = build([(h, 0) for h in HEADS])
texts = [' '.join((p.extract_text() or '').split()) for p in PdfReader(pdf).pages]
toc = [(h, next(i+1 for i,t in enumerate(texts) if i >= 2 and h in t)) for h in HEADS]
pdf = build(toc)
print('pages', len(PdfReader(pdf).pages), toc)
