"""One-page research snapshot for social media: HTML source -> PNG (1080x1350 at 2x) and PDF. Numbers are computed from the working data."""
import pathlib, io, base64
import pandas as pd, qrcode, qrcode.image.svg
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
d = pd.read_csv(ROOT/'data/xapi-working.csv')
URL = 'https://paul-tavershima.github.io/project-02-student-engagement-academic-performance/'
q = qrcode.make(URL, image_factory=qrcode.image.svg.SvgPathImage, border=1); buf = io.BytesIO(); q.save(buf)
qr = 'data:image/svg+xml;base64,' + base64.b64encode(buf.getvalue()).decode()
med = d.groupby('Class')[['raisedhands','VisITedResources']].median().loc[['L','M','H']]
def bars(col, label):
    rows = ''.join(f'<div class="bar"><span>{n}</span><i style="width:{med.loc[c,col]*4.1:.0f}px;background:{k}"></i><b>{med.loc[c,col]:.0f}</b></div>' for c,n,k in [('L','Low','#A86F12'),('M','Medium','#16A6A0'),('H','High','#10263F')])
    return f'<div class="grp"><h3>{label}</h3>{rows}</div>'
ab = pd.crosstab(d.absent_gt7, d.Class, normalize='index')*100; nab = d.absent_gt7.value_counts()
def stack(flag, label):
    r = ab.loc[flag]; n = nab[flag]
    segs = ''.join(f'<i style="width:{r[c]:.1f}%;background:{k}">{"" if r[c]<7 else f"{r[c]:.0f}%"}</i>' for c,k in [('L','#A86F12'),('M','#16A6A0'),('H','#10263F')])
    return f'<div class="st"><span>{label}<small>{n} students</small></span><div class="sb">{segs}</div></div>'
legend = '<div class="lg"><span><i style="background:#A86F12"></i>Low results</span><span><i style="background:#16A6A0"></i>Medium</span><span><i style="background:#10263F"></i>High</span></div>'
low_u7, low_o7 = ab.loc[0,'L'], ab.loc[1,'L']
html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Research snapshot: student engagement</title><link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;700&family=Manrope:wght@700;800&display=swap" rel="stylesheet"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1080px;height:1350px;overflow:hidden;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{font-family:"DM Sans",sans-serif;color:#10263F;background:#F5F8FA;display:flex;flex-direction:column}}
h1,h2,h3,.big{{font-family:"Manrope","DM Sans",sans-serif}}
header{{background:#10263F;color:#fff;padding:28px 48px 24px}}
.brand{{color:#65D5D0;font-weight:700;font-size:20px;letter-spacing:.08em}}
h1{{font-size:48px;line-height:1.08;letter-spacing:-.025em;margin:10px 0 10px;font-weight:800}}
.q{{font-size:24px;line-height:1.35;color:#dce8ef}}
.glance{{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;padding:16px 48px;background:#fff;border-bottom:4px solid #16A6A0;font-size:18px;line-height:1.35}}
.glance b{{display:block;color:#0F7D79;font-size:15px;letter-spacing:.09em;margin-bottom:3px}}
main{{padding:18px 48px 0;display:grid;grid-template-columns:1fr 1fr;gap:16px}}
.card{{background:#fff;border-radius:18px;padding:18px 22px;border:1px solid #E2E9EE}}
.card h2{{font-size:23px;line-height:1.25;margin-bottom:10px}}
.card p{{font-size:18px;line-height:1.35;color:#40566b;margin-top:8px}}
.grp h3{{font-size:17px;margin:8px 0 2px;color:#0F7D79}}
.bar{{display:flex;align-items:center;gap:9px;font-size:17px;margin:5px 0}}.bar span{{width:66px}}.bar i{{height:20px;border-radius:0 5px 5px 0}}.bar b{{font-size:17px}}
.st{{margin:12px 0}}.st span{{display:block;font-size:17px;font-weight:700;margin-bottom:4px}}.st small{{font-weight:400;color:#40566b;margin-left:6px}}
.sb{{display:flex;height:34px;border-radius:7px;overflow:hidden}}.sb i{{color:#fff;font-style:normal;font-weight:700;font-size:16px;display:flex;align-items:center;justify-content:center}}
.lg{{display:flex;gap:14px;font-size:15px;margin-top:4px;flex-wrap:wrap}}.lg i{{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:5px}}
.wide{{grid-column:1/-1;display:grid;grid-template-columns:1.2fr 1fr 1fr;gap:20px;align-items:center;border:2px solid #E9A943;background:#FFFBF2}}
.wide h2{{margin:0}}.wide .big{{font-size:44px;font-weight:800;line-height:1;color:#9a6410;letter-spacing:-.03em}}.wide small{{display:block;font-size:16px;color:#40566b;margin-top:4px;line-height:1.3}}
.meaning{{margin:16px 48px 0;background:#10263F;color:#fff;border-radius:16px;padding:15px 22px;font-size:20px;line-height:1.4}}.meaning b{{color:#65D5D0}}
.recs{{margin:14px 48px 0}}.recs h2{{font-size:21px;margin-bottom:8px}}
ol{{list-style:none;display:grid;grid-template-columns:repeat(3,1fr);gap:12px}}
li{{background:#fff;border-top:4px solid #16A6A0;border-radius:10px;padding:10px 14px;font-size:17px;line-height:1.33}}li b{{display:block}}
footer{{margin-top:auto;padding:12px 48px 18px;display:flex;gap:22px;align-items:center;border-top:1px solid #d5e0e7;background:#fff;font-size:13.5px;line-height:1.45;color:#40566b}}
footer img{{width:118px;height:118px}}footer b{{color:#10263F}}
</style></head><body>
<header><div class="brand">PAUL T. TAVERSHIMA | DATA &amp; INSIGHT</div>
<h1>Does being active in class and online mean better results?</h1>
<div class="q">Student engagement and academic performance across school stages</div></header>
<section class="glance">
<div><b>WHO</b>480 student records from one online learning platform (lower, middle and high school)</div>
<div><b>WHAT</b>Hand-raising, resource visits, announcements and discussion, compared with results</div>
<div><b>HOW</b>Group comparisons, rank correlations and statistical models. Associations only</div></section>
<main>
<div class="card"><h2>1 · More active students tended to have higher results</h2>{bars('raisedhands','Times a student raised a hand (typical score, 0–100)')}{bars('VisITedResources','Visits to learning resources (typical score, 0–100)')}<p style="font-size:15px;margin-top:6px">Typical = median score in each results group.</p></div>
<div class="card"><h2>2 · Days absent are strongly linked too</h2>{legend}{stack(0,'7 days absent or fewer')}{stack(1,'More than 7 days absent')}<p>Share of students in each results group. <b>{low_o7:.0f}%</b> of students with more than 7 absences had Low results, against <b>{low_u7:.0f}%</b> of the rest.</p></div>
<div class="card wide"><div><h2>3 · The same pattern in every school stage</h2><small>Only discussion differed. High school has only 33 students, so firm conclusions about it are not possible.</small></div>
<div><div class="big">≈ .65</div><small>link strength for hand-raising and resource visits (0 = none, 1 = perfect)</small></div>
<div><div class="big">.32</div><small>for discussion: the weakest signal of the four</small></div></div>
</main>
<section class="meaning"><b>What it means:</b> activity and results go together, but many students overlap, so no activity level can judge any one student. This does not prove that more clicking means more learning.</section>
<section class="recs"><h2>What schools can do</h2><ol>
<li><b>Start a conversation</b>Treat low activity as a prompt to ask, not as a verdict.</li>
<li><b>Look at attendance too</b>Check absence and access barriers before assuming low effort.</li>
<li><b>Test before trusting</b>Check any early-warning flag on new classes first.</li></ol></section>
<footer><img src="{qr}" alt="QR code to the full project"><div>
<b>Limitations:</b> one platform, around 2016; not representative of all schools; no student IDs; results show association, not cause.<br>
<b>Data:</b> Amrieh, E. A., Hamtini, T., &amp; Aljarah, I. (2016). <i>xAPI-Edu-Data</i> (CC BY-SA 4.0). Full list of sources in the report.<br>
<b>Scan or visit:</b> paul-tavershima.github.io/project-02-student-engagement-academic-performance</div></footer>
</body></html>"""
out = ROOT/'social/research-snapshot.html'; out.write_text(html)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width':1080,'height':1350}, device_scale_factor=2)
    pg.goto(out.as_uri()); pg.wait_for_timeout(500)
    print('footer bottom', pg.evaluate("document.querySelector('footer').getBoundingClientRect().bottom"), 'body scroll', pg.evaluate("document.body.scrollHeight"))
    pg.screenshot(path=str(ROOT/'social/research-snapshot.png'))
    pg.pdf(path=str(ROOT/'social/research-snapshot.pdf'), width='1080px', height='1350px', print_background=True); b.close()
