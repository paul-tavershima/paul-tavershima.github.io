import pandas as pd, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
d = pd.read_csv(ROOT/'data/raw/student-mat.csv', sep=';')
cols = ['school','sex','address','age','famsize','Medu','Fedu','Mjob','famsup','failures','studytime','goout','Walc','schoolsup','paid','activities','internet','higher','absences','G1','G2','G3']
t = (ROOT/'scripts/dashboard_template.html').read_text()
(ROOT/'dashboard/index.html').write_text(t.replace('__COLS__', json.dumps(cols)).replace('__ROWS__', json.dumps(d[cols].values.tolist(), separators=(',',':'))))
