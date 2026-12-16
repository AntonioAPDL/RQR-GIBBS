"""Verify the stored compact audit or a fresh full reconstruction."""
from pathlib import Path
import json
import sys

import pandas as pd
from compare import HERE, provenance, load


def check(directory):
    provenance_data = provenance()
    assert all(value == 'matched' for value in provenance_data['tables'].values())
    assert provenance_data['tables'] == json.loads((directory/'provenance.json').read_text())['tables']
    for name in ('comparison.csv', 'boundary.csv'):
        pd.testing.assert_frame_equal(load(directory/name), load(HERE/name), check_exact=False,
                                      check_dtype=False, rtol=1e-9, atol=1e-10)
    x = load(directory/'comparison.csv')
    f = load(directory/'boundary.csv')
    assert len(x)==17 and x.label.is_unique and x.attempted.sum()==1640
    assert x.eligible.sum()==1073 and x.exact_eligible.sum()==1085
    assert x.count_changes.sum()==29 and x.gate_changes.sum()==len(f)==12
    assert not x.old_decimal_counts.any() and not x.old_decimal_gates.any()
    assert not x.unresolved.any() and not x.display_count_changes.any() and not x.stress.any()
    assert x.max_gap.max()<1e-6 and x.raw_infeasible.sum()==1272
    for v in ('mode','decimal','mode_api'):
        assert (x.historic==x[v]).all()
    assert list(x.loc[x['mode']!=x.mode_scan,'label'])==['sim55001']
    assert (f.observed==499).all() and (f['count']==500).all()
    assert (f.prob < .995).all() and (f.exact_prob >= .995).all()
    print('Verified staged hashes, 17 menu summaries and all 12 recorded gate changes.')


if __name__ == '__main__':
    check(Path(sys.argv[1]) if len(sys.argv)>1 else HERE)
