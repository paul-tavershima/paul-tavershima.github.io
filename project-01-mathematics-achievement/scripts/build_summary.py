"""report/executive-summary.md -> one-page HTML and PDF."""
import pathlib, subprocess
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
body = subprocess.run(['pandoc','-f','markdown+hard_line_breaks+lists_without_preceding_blankline','-t','html',str(ROOT/'report/executive-summary.md')], capture_output=True, text=True, check=True).stdout
html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Executive summary: mathematics achievement</title>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;700&family=Manrope:wght@700;800&display=swap" rel="stylesheet">
<style>body{{font:15px/1.55 "DM Sans",sans-serif;color:#26394b;max-width:760px;margin:0 auto;padding:24px 16px;background:#fff}}h1,h2{{font-family:"Manrope",sans-serif;color:#10263f}}h1{{border-bottom:4px solid #16a6a0;padding-bottom:8px;margin:0 0 10px}}h2{{font-size:1.05rem;margin:16px 0 6px}}p{{margin:8px 0}}li{{margin:3px 0}}a{{color:#0f7d79;overflow-wrap:anywhere}}@media print{{body{{font-size:12.5px;padding:0;max-width:none}}}}</style></head><body>{body}</body></html>"""
out = ROOT/'report/executive-summary.html'; out.write_text(html)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(); pg.goto(out.as_uri(), wait_until='load')
    pg.pdf(path=str(ROOT/'report/executive-summary.pdf'), format='A4', margin={k:'16mm' for k in ('top','bottom','left','right')}); b.close()
