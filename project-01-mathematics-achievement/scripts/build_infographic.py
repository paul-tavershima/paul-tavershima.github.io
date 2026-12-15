"""LinkedIn research snapshot: editable HTML source -> PNG (1080x1350 canvas at 2x) and PDF. All numbers read from outputs."""
import json, pathlib, io, base64
import pandas as pd, qrcode, qrcode.image.svg
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
R = json.load(open(ROOT/'outputs/results.json'))
d = pd.read_csv(ROOT/'data/student-mat-working.csv')
URL = 'https://paul-tavershima.github.io/project-01-mathematics-achievement/'
q = qrcode.make(URL, image_factory=qrcode.image.svg.SvgPathImage, border=1); buf = io.BytesIO(); q.save(buf)
qr = 'data:image/svg+xml;base64,' + base64.b64encode(buf.getvalue()).decode()

low, rest = d[d.G1 < 10], d[d.G1 >= 10]
pl, pr = round(100*(low.G3 < 10).mean()), round(100*(rest.G3 < 10).mean())
zn = R['zero_n']; zpct = R['zero_pct']; other = round(R['zero_absence']['positive_zero_abs_pct'])
fail = d.groupby('failures').G3.agg(['mean','size'])
counts = d.G3.value_counts().reindex(range(21), fill_value=0)
hist = ''.join(f'<rect x="{i*20}" y="{100-v*1.7:.1f}" width="17" height="{v*1.7:.1f}" rx="2" fill="{"#E9A943" if i==0 else "#16A6A0"}"/>' for i,v in counts.items())
hist += ''.join(f'<text x="{i*20+8.5}" y="119" text-anchor="middle">{i}</text>' for i in (0,5,10,15,20))
fb = ''.join(f'<div class="bar"><span>{"No" if i==0 else i} failure{"s" if i!=1 else ""}</span><i style="width:{r["mean"]*14:.0f}px"></i><b>{r["mean"]:.1f}</b></div>' for i,r in fail.iterrows())

html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Research snapshot: mathematics achievement</title><link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;700&family=Manrope:wght@700;800&display=swap" rel="stylesheet"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1080px;height:1350px;overflow:hidden;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{font-family:"DM Sans",sans-serif;color:#10263F;background:#F5F8FA;display:flex;flex-direction:column}}
h1,h2,.big{{font-family:"Manrope","DM Sans",sans-serif}}
header{{background:#10263F;color:#fff;padding:30px 48px 26px}}
.brand{{color:#65D5D0;font-weight:700;font-size:20px;letter-spacing:.08em}}
h1{{font-size:50px;line-height:1.08;letter-spacing:-.025em;margin:10px 0 10px;font-weight:800}}
.q{{font-size:23px;line-height:1.35;color:#dce8ef}}
.glance{{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;padding:18px 48px;background:#fff;border-bottom:4px solid #16A6A0;font-size:18px;line-height:1.35}}
.glance b{{display:block;color:#0F7D79;font-size:15px;letter-spacing:.09em;margin-bottom:3px}}
main{{padding:20px 48px 0;display:grid;grid-template-columns:1fr 1fr;gap:16px}}
.card{{background:#fff;border-radius:18px;padding:20px 22px;border:1px solid #E2E9EE}}
.big{{font-size:68px;font-weight:800;line-height:1;letter-spacing:-.04em}}
.card h2{{font-size:22px;line-height:1.25;margin-bottom:12px}}
.card p{{font-size:18px;line-height:1.35;color:#40566b;margin-top:8px}}
.pair{{display:flex;gap:30px;align-items:flex-end}} .pair small{{display:block;font-size:16px;color:#40566b;margin-top:4px}}
.bar{{display:flex;align-items:center;gap:9px;font-size:16px;margin:7px 0}} .bar span{{width:92px}} .bar i{{height:19px;background:#16A6A0;border-radius:0 4px 4px 0}}
svg text{{font-size:15px;fill:#40566b}}
.wide{{grid-column:1/-1;display:flex;gap:26px;border:2px solid #E9A943;background:#FFFBF2}}
.meaning{{margin:16px 48px 0;background:#10263F;color:#fff;border-radius:16px;padding:16px 22px;font-size:20px;line-height:1.4}} .meaning b{{color:#65D5D0}}
.recs{{margin:16px 48px 0}} .recs h2{{font-size:21px;margin-bottom:8px}}
ol{{list-style:none;display:grid;grid-template-columns:repeat(3,1fr);gap:12px;counter-reset:n}}
li{{counter-increment:n;background:#fff;border-top:4px solid #16A6A0;border-radius:10px;padding:11px 14px;font-size:17px;line-height:1.35}}
li b{{display:block}}
footer{{margin-top:auto;padding:14px 48px 20px;display:flex;gap:22px;align-items:center;border-top:1px solid #d5e0e7;background:#fff;font-size:14px;line-height:1.45;color:#40566b}}
footer img{{width:118px;height:118px}} footer b{{color:#10263F}}
</style></head><body>
<header><div class="brand">PAUL T. TAVERSHIMA | DATA &amp; INSIGHT</div>
<h1>Understanding Mathematics<br>Achievement</h1>
<div class="q">Which student, family and school factors are associated with final mathematics grades?</div></header>
<section class="glance">
<div><b>WHO</b>{len(d)} students in two Portuguese secondary schools (UCI Student Performance data)</div>
<div><b>WHAT</b>Final grade (0–20) against earlier grades, family, behaviour and school factors</div>
<div><b>HOW</b>Group comparisons, correlations, regression, and a separate study of zero grades</div></section>
<main>
<div class="card"><h2>1 · Early grades give an early warning</h2>
<div class="pair"><div><div class="big" style="color:#0F7D79">{pl}%</div><small>of students below 10<br>in the first period</small></div><div><div class="big" style="color:#8a9aab">{pr}%</div><small>of everyone else</small></div></div>
<p><b>finished below the pass mark of 10.</b></p></div>
<div class="card"><h2>2 · Past failure is the strongest background factor</h2>{fb}<p>Mean final grade, out of 20.</p></div>
<div class="card wide"><div style="width:440px"><h2>3 · {zn} students scored zero</h2>
<svg width="420" height="126" viewBox="0 0 420 126">{hist}</svg><p>Final grade distribution. Zero in gold ({zpct:.1f}%).</p></div>
<div style="flex:1"><div class="big" style="color:#9a6410">{zn} of {zn}</div>
<p style="font-size:21px;color:#10263F"><b>had zero recorded absences</b>, against {other}% of other students.</p>
<p>The data do not say why. A zero is not proof of no effort or non-attendance.</p></div></div>
</main>
<section class="meaning"><b>What it means:</b> background factors alone explain only about {R['models']['all']['r2']*100:.0f}% of the differences in grades. Early classroom evidence tells teachers far more. These are associations, not causes.</section>
<section class="recs"><h2>What schools can do</h2><ol>
<li><b>Act after period one</b>Run a short diagnostic with students below 10, starting with 7 and under.</li>
<li><b>Explain every zero</b>Record a reason code and check the attendance entry.</li>
<li><b>Track support</b>Log when help starts and compare grades before and after.</li></ol></section>
<footer><img src="{qr}" alt="QR code to the full project"><div>
<b>Limitations:</b> two schools, older observational data; findings may not apply elsewhere; recommendations are untested.<br>
<b>Source:</b> Cortez, P., &amp; Silva, A. M. G. (2008). Using data mining to predict secondary school student performance. In <i>Proceedings of 5th Annual Future Business Technology Conference</i> (pp. 5–12). EUROSIS. Data: https://doi.org/10.24432/C5TG7T (CC BY 4.0)<br>
<b>Full research:</b> paul-tavershima.github.io/project-01-mathematics-achievement</div></footer>
</body></html>"""
out = ROOT/'linkedin/linkedin-research-snapshot.html'; out.write_text(html)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width':1080,'height':1350}, device_scale_factor=2)
    pg.goto(out.as_uri()); pg.wait_for_timeout(500)
    over = pg.evaluate("document.querySelector('footer').getBoundingClientRect().bottom"); print('footer bottom', over)
    pg.screenshot(path=str(ROOT/'linkedin/linkedin-research-snapshot.png'))
    pg.pdf(path=str(ROOT/'linkedin/linkedin-research-snapshot.pdf'), width='1080px', height='1350px', print_background=True); b.close()
