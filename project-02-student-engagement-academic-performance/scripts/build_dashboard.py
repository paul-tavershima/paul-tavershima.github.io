"""Embeds the working data (compact) into dashboard/index.html. Run from the project root."""
import pandas as pd, numpy as np, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
df = pd.read_csv(ROOT/'data/xapi-working.csv')
E = ['raisedhands','VisITedResources','AnnouncementsView','Discussion']
comp = df.groupby('StageID')[E].rank(pct=True).mean(axis=1)
lo = comp.groupby(df.StageID).transform(lambda s: s.quantile(.25)); hi = comp.groupby(df.StageID).transform(lambda s: s.quantile(.75))
band = np.where(comp <= lo, 0, np.where(comp >= hi, 2, 1))
stg = df.StageID.map({'lowerlevel':0,'MiddleSchool':1,'HighSchool':2}); cls = df.Class.map({'L':0,'M':1,'H':2})
rows = [[int(a),int(b),*[int(x) for x in r],int(c),int(d)] for a,b,r,c,d in zip(stg,cls,df[E].values,df.absent_gt7,band)]
# the JS row layout: [stage, class, rh, rv, an, di, absent, band]
t = (ROOT/'scripts/dashboard_template.html').read_text()
(ROOT/'dashboard/index.html').write_text(t.replace('__COLS__', json.dumps(['stage','class']+E+['absent_gt7','band'])).replace('__ROWS__', json.dumps(rows, separators=(',',':'))))
print(len(rows), pd.crosstab(band, df.Class))
