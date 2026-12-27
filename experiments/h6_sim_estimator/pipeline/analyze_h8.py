"""Aggregate H8 exactly as protocol_h8.md defines. Reads results_h8/h8_*.json (all trajectories, rules R0 and R1, B0/B1/B2)."""
import glob, json, pathlib
import numpy as np

RES = pathlib.Path(__file__).parents[1] / 'results_h8'
rows = []
for f in sorted(glob.glob(str(RES / 'h8_*.json'))):
    rows += json.load(open(f))
TR = ['T1', 'T2', 'T3', 'T4']
DIV = 0.5


def sel(traj, rule, run, est):
    return [r for r in rows if r['traj'] == traj and r['rule'] == rule and r['run'] == run and r['est'] == est]


def med(traj, rule, run, est, key):
    return float(np.median([r[key] for r in sel(traj, rule, run, est)]))


def ndiv(traj, rule, run, est):
    return int(sum(r['pos_rmse'] > DIV for r in sel(traj, rule, run, est)))


out = []; P = out.append
P('## H8-1 position bound (R1): median pos RMSE(B1) <= 0.25 x median pos RMSE(B0), clear/low/medium(4 sources), all trajectories (12 cells); criterion >= 11/12')
n1 = 0
for tj in TR:
    for run in ('clear_all4', 'low_all4', 'medium_repeat2'):
        b0 = med(tj, 'R1', run, 'B0', 'pos_rmse'); b1 = med(tj, 'R1', run, 'B1', 'pos_rmse'); ok = b1 <= 0.25 * b0; n1 += ok
        P(f'- {tj} {run}: B0 {b0:.3f} m, B1 {b1:.3f} m, ratio {b1/b0:.3f} -> {"PASS" if ok else "FAIL"}')
P(f'- cells passed: {n1}/12 -> {"SUPPORTED" if n1 >= 11 else "NOT SUPPORTED"}')
P('\n## H8-2 beam attitude aid (R1), 2 sources, medium: (a) att RMSE(B2) <= 0.5 x att RMSE(B1) in >= 4 of 8 cells; (b) pos RMSE(B2) <= 1.5 x pos RMSE(B1) in >= 7 of 8 cells')
na = nb = 0
for tj in TR:
    for run in ('medium_pair_wide', 'medium_pair_narrow'):
        a1, a2 = med(tj, 'R1', run, 'B1', 'att_rmse'), med(tj, 'R1', run, 'B2', 'att_rmse')
        p1, p2 = med(tj, 'R1', run, 'B1', 'pos_rmse'), med(tj, 'R1', run, 'B2', 'pos_rmse')
        oka, okb = a2 <= 0.5 * a1, p2 <= 1.5 * p1; na += oka; nb += okb
        P(f'- {tj} {run}: att B1 {a1:.3f} B2 {a2:.3f} (ratio {a2/a1:.3f}) {"PASS" if oka else "FAIL"}; pos B1 {p1:.3f} B2 {p2:.3f} (ratio {p2/p1:.3f}) {"PASS" if okb else "FAIL"}')
P(f'- (a) {na}/8 -> {"SUPPORTED" if na >= 4 else "NOT SUPPORTED"}; (b) {nb}/8 -> {"SUPPORTED" if nb >= 7 else "NOT SUPPORTED"}')
P('\n## H8-3 association rule generalizes: R1 divergent seeds (pos RMSE > 0.5 m) <= 2/30 in 32 medium cells, criterion >= 30/32; and R0 total >= 16 (problem replicates)')
M = ['medium_repeat2', 'medium_pair_wide', 'medium_pair_narrow', 'medium_missing3']
cells = [(tj, run, est, ndiv(tj, 'R1', run, est)) for tj in TR for run in M for est in ('B1', 'B2')]
r0tot = sum(ndiv(tj, 'R0', run, est) for tj in TR for run in M for est in ('B1', 'B2'))
ok_cells = sum(c[3] <= 2 for c in cells)
P(f'- R1 cells <= 2: {ok_cells}/32 (cells above 2: {[c for c in cells if c[3] > 2]}) -> {"SUPPORTED" if ok_cells >= 30 else "NOT SUPPORTED"}')
P(f'- R0 divergent seeds total: {r0tot} -> {"replicated" if r0tot >= 16 else "NOT replicated (H8-3 uninformative)"}')
P('\n## C0 control: accepted point updates with no active source (max over seeds)')
for tj in TR:
    P(f'- {tj}: ' + ', '.join(f'{rule} {run} {est} {max([r["acc_pt"] for r in sel(tj, rule, run, est)] or [-1])}' for rule in ('R0', 'R1') for run in ('gate0', 'medium_off') for est in ('B1', 'B2')))
P('\n## H8-4 per-trajectory table (median pos m / att deg; divergent seeds /30), rule R1; rule R0 divergent in brackets')
P('| traj | run | B0 | B1 | B2 | div B1 [R0] | div B2 [R0] |')
P('|---|---|---|---|---|---|---|')
for tj in TR:
    for run in ('clear_all4', 'low_all4', 'medium_repeat2', 'high_all4', 'medium_pair_wide', 'medium_pair_narrow', 'medium_missing3'):
        f = lambda e: f'{med(tj, "R1", run, e, "pos_rmse"):.3f} / {med(tj, "R1", run, e, "att_rmse"):.2f}'
        P(f'| {tj} | {run} | {f("B0")} | {f("B1")} | {f("B2")} | {ndiv(tj,"R1",run,"B1")} [{ndiv(tj,"R0",run,"B1")}] | {ndiv(tj,"R1",run,"B2")} [{ndiv(tj,"R0",run,"B2")}] |')
text = '\n'.join(out)
(RES / 'h8_summary.md').write_text(text, encoding='utf-8'); print(text)
