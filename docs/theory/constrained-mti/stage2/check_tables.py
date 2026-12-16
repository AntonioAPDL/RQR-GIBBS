"""Check reported design sizes, cross-table consistency and local source links."""
from pathlib import Path
import re
import numpy as np
import pandas as pd

here = Path(__file__).resolve().parent

def read(name, keys, size):
    df = pd.read_csv(here / (name+'.csv'))
    assert len(df) == size and not df.duplicated(keys.split()).any(), name
    return df

def check_events(df, joint, mean):
    assert df[[joint,mean,'mass']].apply(lambda s: s.between(0,1).all()).all()
    assert (df[joint] <= df[[mean,'mass']].min(axis=1)+1.e-8).all()
    assert (df[joint]+1.e-8 >= df[mean]+df.mass-1).all()
    assert np.max(abs(df[joint]*df.reps - np.round(df[joint]*df.reps))) < 1.e-5

d = read("diagnostic_results","law n method",120)
o = read("ordinary","n",3)
s = read("skew","law n method",24)
v = read("standardized","law n method",48)
w = read("local","n d",15)
b = read("scan_pilot","n law allowance",18)
for df,evt,mean in [(d,"joint","mean_pass"), (s,"ok","meanpass"),
                    (v,"joint","meanpass"), (w,"joint","mean_pass")]:
    check_events(df,evt,mean)
assert (d.reps==10000).all() and (s.reps==8000).all()
assert (v.reps==4096).all() and (w.reps==3000).all()
common = d.query("law=='LN' and method=='common'").sort_values('n')
for field, comparison in [('seed','seed'),('joint','joint_a'),('width','width_a'),
                          ('k','k'),('fractional','fractional')]:
    assert np.allclose(common[field],o.sort_values('n')[comparison])
assert np.allclose(common.joint,[.8945,.9215,.9313])
assert (o.cost>=0).all() and (s.cost>=0).all() and (b.old_width>=b.new_width).all()
assert np.allclose(o.joint_b-o.joint_a,o.change)
assert np.allclose(d.joint-d.gain+d.loss,d.joint-d.d_joint)
assert (s.query("method=='common'").change==0).all()
assert b.old_fail.max()<=2000 and b.new_fail.max()<=2000
for p in here.glob("*.md"):
    for link in re.findall(r'\]\(([^)\s]+)\)',p.read_text()):
        if not link.startswith(('http','#')):
            assert (here/link.split('#')[0]).exists(), (p,link)
print("Result tables and relative links passed.")
