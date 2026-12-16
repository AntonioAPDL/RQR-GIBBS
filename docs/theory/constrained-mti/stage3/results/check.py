"""Cross-check the published development summaries against their denominators."""
from pathlib import Path
from hashlib import sha256
import json
import numpy as np
import pandas as pd
from scipy.stats import beta

d = Path(__file__).resolve().parents[1]
def read(path):
    return pd.read_csv(d/path)

def main():
    assert __debug__
    manifest = json.loads((d/"smoke/manifest.json").read_text())
    for path, h in manifest["inputs"].items():
        assert sha256((d.parents[3]/path).read_bytes()).hexdigest()==h
    design = read("smoke/design.csv")
    tab = read("smoke/cells.csv")
    key = ["law_id", "n", "content", "k"]
    assert len(design)==108 and not design.duplicated(key).any()
    assert (design.panel=="original").sum()==72
    assert [(design.omit==i).sum() for i in (0,2)]==[36,24]
    assert len(tab)==648 and not tab.duplicated(key+["method"]).any()
    assert tab.attempts.sum()==20736 and (tab.attempts==tab.returned).all()
    assert (tab.joint<=tab[["mass","mean"]].min(axis=1)).all()
    forced = tab.query("k==n")
    assert (forced.range==32).all() and forced.groupby(key).joint.nunique().eq(1).all()
    bounds = read("results/envelope.csv")
    r = read("smoke/range.csv")
    allcases = design.merge(bounds,on=key,validate="1:1").merge(
        r,on=["law_id","n","content","panel"],validate="1:1",how="left")
    assert len(allcases)==108 and allcases.joint.notna().sum()==36
    impossible = (allcases.oracle<.95)
    forced_fail = (allcases.joint<.95)
    assert (impossible.sum(),forced_fail.sum(),(impossible|forced_fail).sum())==(20,21,23)
    assert (impossible==(allcases.n<allcases.first_n)).all()
    f = read("pilot/focused.csv")
    assert len(f)==56 and not f.duplicated(["law","n","method"]).any()
    assert f.attempted.sum()==112000 and (f.returned==2000).all()
    assert f.errors.sum()==0 and f.clipped.sum()==833
    assert read("pilot/replay.csv").checks.sum()==4000
    assert read("pilot/records.csv").rows.sum()==112000
    np.testing.assert_allclose(f.low+f.high,(1-f.meanpass)*2000,atol=1.e-9)
    assert (f.joint<=f[["mass","meanpass"]].min(axis=1)).all()
    assert f.loc[f.method=="scan","joint"].eq(0).all()
    for row in f.itertuples():
        j = round(row.joint*2000)
        lo = beta.ppf(.025,j,2001-j) if j else 0
        hi = beta.ppf(.975,j+1,2000-j) if j<2000 else 1
        np.testing.assert_allclose([row.joint_lo,row.joint_hi],[lo,hi],atol=1.e-10)
        ref = f[(f.law==row.law)&(f.n==row.n)&(f.method=="common_A")].iloc[0]
        diff = (row.gain-row.loss)/2000
        se = np.sqrt(((row.gain+row.loss)/2000-diff**2)/1999)
        np.testing.assert_allclose([row.joint-ref.joint,row.d_joint,row.se_joint],
                                   [diff,diff,se],atol=1.e-10)
    ln = f[(f.law=="LN")&(f.method=="common_A")].sort_values("n")
    np.testing.assert_allclose(ln.joint,[.887,.926])
    print("Checked 108 designs, 36 range integrals, 23 exclusions, 56 pilot rows and paired SEs.")
if __name__=="__main__":
    main()
