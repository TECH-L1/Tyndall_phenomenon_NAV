"""Aggregate H6 results exactly as protocol.md sec. 4-5 defines (no other criteria)."""
import json
import pathlib
import sys

import numpy as np
from scipy.stats import wilcoxon

HERE = pathlib.Path(__file__).parent
RES = HERE.parent / 'results'
rows = json.loads(next(RES.glob('metrics_gate0_*.json')).read_text())
SIM = pathlib.Path('C:/2_sim_for_Tyndall/outputs/detections')


def get(run, est, key):
    return np.array([r[key] for r in sorted(rows, key=lambda r: r['seed']) if r['run'] == run and r['est'] == est])


def med(x):
    return float(np.median(x))


def pct(x):
    return f"{np.percentile(x, 5):.3f}-{np.percentile(x, 95):.3f}"


out = []
P = out.append
runs = sorted({r['run'] for r in rows})
P('## Per-condition summary (median over 30 seeds; [5-95] percentile in brackets)')
P('| run | est | pos RMSE m | att RMSE deg | pos max m | acc pt | acc ang | mis-assoc pt |')
P('|---|---|---|---|---|---|---|---|')
for run in runs:
    for est in ('B0', 'B1', 'B2'):
        pr, ar, pm = get(run, est, 'pos_rmse'), get(run, est, 'att_rmse'), get(run, est, 'pos_max')
        ap, aa, mi = get(run, est, 'acc_pt'), get(run, est, 'acc_ang'), get(run, est, 'mis_pt')
        P(f'| {run} | {est} | {med(pr):.3f} [{pct(pr)}] | {med(ar):.3f} [{pct(ar)}] | {med(pm):.3f} | {med(ap):.0f} | {med(aa):.0f} | {med(mi):.0f} |')

P('\n## H6-1 (B1 vs B0, all four sources): criterion pos <= 0.25x and att <= 0.5x')
n_pass = 0
for run in ('clear_all4', 'low_all4', 'medium_all4', 'high_all4'):
    rp = med(get(run, 'B1', 'pos_rmse')) / med(get(run, 'B0', 'pos_rmse'))
    ra = med(get(run, 'B1', 'att_rmse')) / med(get(run, 'B0', 'att_rmse'))
    ok = rp <= 0.25 and ra <= 0.5
    n_pass += ok
    P(f'- {run}: pos ratio {rp:.3f}, att ratio {ra:.3f} -> {"PASS" if ok else "FAIL"}')
P(f'- conditions passed: {n_pass}/4')

P('\n## H6-3 (B2 vs B1)')
for run in ('medium_pair_wide', 'medium_pair_narrow'):
    p1, p2 = get(run, 'B1', 'pos_rmse'), get(run, 'B2', 'pos_rmse')
    a1, a2 = get(run, 'B1', 'att_rmse'), get(run, 'B2', 'att_rmse')
    rp, ra = med(p2) / med(p1), med(a2) / med(a1)
    pw_p = wilcoxon(p1, p2).pvalue
    pw_a = wilcoxon(a1, a2).pvalue
    ok = (rp <= 0.5 or ra <= 0.5) and (pw_p < 0.01 if rp <= 0.5 else True) and (pw_a < 0.01 if ra <= 0.5 else True)
    P(f'- {run}: pos ratio {rp:.3f} (p={pw_p:.2e}), att ratio {ra:.3f} (p={pw_a:.2e}) -> {"PASS" if ok else "FAIL"}')
for run in ('clear_all4', 'low_all4', 'medium_all4', 'high_all4'):
    rp = med(get(run, 'B2', 'pos_rmse')) / med(get(run, 'B1', 'pos_rmse'))
    ra = med(get(run, 'B2', 'att_rmse')) / med(get(run, 'B1', 'att_rmse'))
    P(f'- {run} (no-harm check, <= 1.1): pos ratio {rp:.3f}, att ratio {ra:.3f} -> {"PASS" if rp <= 1.1 and ra <= 1.1 else "FAIL"}')

P('\n## C0 control: accepted point updates with no active source')
for run in ('gate0', 'medium_off'):
    for est in ('B1', 'B2'):
        P(f'- {run} {est}: accepted point updates per seed, median {med(get(run, est, "acc_pt")):.0f}, max {get(run, est, "acc_pt").max():.0f}')

P('\n## Determinism check (repeat conditions vs medium_all4 detection caches)')
ref = json.loads((SIM / 'medium_all4.json').read_text())
for k in range(2, 6):
    other = json.loads((SIM / f'medium_repeat{k}.json').read_text())
    same = ref['left'] == other['left'] and ref['right'] == other['right']
    P(f'- medium_repeat{k}: detections identical = {same}')

text = '\n'.join(out)
(RES / 'h6_summary.md').write_text(text, encoding='utf-8')
print(text)
