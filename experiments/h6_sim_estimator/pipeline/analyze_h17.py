"""Aggregate H17 exactly as protocol_h17.md defines. Reads results_h17/h17.json, writes h17_summary.md."""
import json, pathlib
import numpy as np

RES = pathlib.Path(__file__).parents[1] / 'results_h17'
rows = json.load(open(RES / 'h17.json'))
TR = ['T5', 'T6']
out = []; P = out.append


def sel(t, run, e, rule='R1'):
    return [r for r in rows if r['traj'] == t and r['run'] == run and r['est'] == e and r['rule'] == rule]


def med(k, *a, **kw):
    return float(np.median([r[k] for r in sel(*a, **kw)]))


def nd(*a, **kw):
    return int(sum(r['pos_rmse'] > 0.5 for r in sel(*a, **kw)))


P('# H17: larger-amplitude (T5) and faster (T6) trajectories (seeds 1200-1229, measured IMU noise, matched Q, R1, sigma_px 1 px)\n')
P('## inertial-only (B0) per trajectory: position [m] / attitude [deg]')
for t in TR:
    P(f'- {t}: {med("pos_rmse", t, "medium_repeat2", "B0"):.3f} / {med("att_rmse", t, "medium_repeat2", "B0"):.3f}')
P('\n## H17-1 position bound: B1/B0 position ratio <= 0.25 in at least 5 of 6 cells (clear, low, medium_repeat2 x T5, T6)')
n1 = 0
for t in TR:
    b0 = med('pos_rmse', t, 'medium_repeat2', 'B0')
    for run in ('clear_all4', 'low_all4', 'medium_repeat2'):
        b1 = med('pos_rmse', t, run, 'B1'); ok = b1 <= 0.25 * b0; n1 += ok
        P(f'- {t} {run}: B0 {b0:.3f}, B1 {b1:.4f}, ratio {b1 / b0:.4f} -> {"PASS" if ok else "FAIL"}')
P(f'- cells passed {n1}/6 -> {"SUPPORTED" if n1 >= 5 else "NOT SUPPORTED"}')
P('\n## H17-2 beam gain (medium_pair_wide, medium_pair_narrow x T5, T6 = 4 cells): (a) att B2/B1 <= 0.5 in >= 2 of 4; (b) pos B2/B1 <= 1.5 in >= 3 of 4')
na = nb = 0
for t in TR:
    for run in ('medium_pair_wide', 'medium_pair_narrow'):
        a1, a2 = med('att_rmse', t, run, 'B1'), med('att_rmse', t, run, 'B2'); p1, p2 = med('pos_rmse', t, run, 'B1'), med('pos_rmse', t, run, 'B2')
        na += a2 <= 0.5 * a1; nb += p2 <= 1.5 * p1
        P(f'- {t} {run}: att B1 {a1:.3f} B2 {a2:.3f} (ratio {a2 / a1:.3f}); pos B1 {p1:.4f} B2 {p2:.4f} (ratio {p2 / p1:.3f})')
P(f'- (a) {na}/4 -> {"SUPPORTED" if na >= 2 else "NOT SUPPORTED"}; (b) {nb}/4 -> {"SUPPORTED" if nb >= 3 else "NOT SUPPORTED"}')
M = ['medium_repeat2', 'medium_pair_wide', 'medium_pair_narrow', 'medium_missing3']
cells = [(t, run, e, nd(t, run, e)) for t in TR for run in M for e in ('B1', 'B2')]
r0 = sum(nd(t, run, e, 'R0') for t in TR for run in M for e in ('B1', 'B2'))
nok = sum(c[3] <= 2 for c in cells)
P(f'\n## H17-3 R1 divergent <= 2/30 in at least 15 of 16 medium cells: {nok}/16 (max {max(c[3] for c in cells)}) -> {"SUPPORTED" if nok >= 15 else "NOT SUPPORTED"}; R0 divergent total {r0} ({"problem present" if r0 >= 8 else "association problem not reproduced (R0 total < 8)"})')
P('\n## H17-4 gain does not depend on motion: median of the 4 B2/B1 attitude ratios (T5, T6 pairs) <= 0.5, and in each of the 4 cells attitude B2 <= 1.0 deg')
rr = []; okb2 = 0
for t in TR:
    for run in ('medium_pair_wide', 'medium_pair_narrow'):
        rr.append(med('att_rmse', t, run, 'B2') / med('att_rmse', t, run, 'B1')); okb2 += med('att_rmse', t, run, 'B2') <= 1.0
P(f'- median ratio {np.median(rr):.3f}; B2 attitude <= 1.0 deg in {okb2}/4 cells -> {"SUPPORTED" if np.median(rr) <= 0.5 and okb2 == 4 else "NOT SUPPORTED"}')
P('\n## C0 control: accepted point and angle updates with sources off (medium_off)')
c0 = sum(r['acc_pt'] + r['acc_ang'] for r in rows if r['run'] == 'medium_off' and r['rule'] == 'R1')
P(f'- total accepted updates {c0} -> {"PASS" if c0 == 0 else "FAIL"}')
P('\n## descriptive: medians [pos m / att deg]')
P('| trajectory | run | B1 | B2 | divergent B1 / B2 |'); P('|---|---|---|---|---|')
for t in TR:
    for run in ('clear_all4', 'low_all4', 'medium_repeat2', 'medium_pair_wide', 'medium_pair_narrow', 'medium_missing3'):
        P(f'| {t} | {run} | {med("pos_rmse", t, run, "B1"):.4f} / {med("att_rmse", t, run, "B1"):.3f} | {med("pos_rmse", t, run, "B2"):.4f} / {med("att_rmse", t, run, "B2"):.3f} | {nd(t, run, "B1")} / {nd(t, run, "B2")} |')
text = '\n'.join(out); (RES / 'h17_summary.md').write_text(text, encoding='utf-8'); print(text)
