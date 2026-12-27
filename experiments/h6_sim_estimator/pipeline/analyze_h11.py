"""Aggregate H11 exactly as protocol_h11.md defines. Reads results_h11/h11_*.json."""
import glob, json, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h11 as X

RES = pathlib.Path(__file__).parents[1] / 'results_h11'
grid = json.load(open(RES / 'h11_grid_T4.json'))
h8m = {}
for t in ('T1', 'T2', 'T3', 'T4'):
    h8m[t] = json.load(open(RES / f'h11_h8med_{t}.json'))
axis = json.load(open(RES / 'h11_axis_T4.json'))
DIV = 0.5


def sel(rows, run, est, rule, **kw):
    return [r for r in rows if r['run'] == run and r['est'] == est and r['rule'] == rule and all(r.get(k) == v for k, v in kw.items())]


def med(rows, run, est, rule, key, **kw):
    return float(np.median([r[key] for r in sel(rows, run, est, rule, **kw)]))


def ndiv(rows, run, est, rule, **kw):
    return int(sum(r['pos_rmse'] > DIV for r in sel(rows, run, est, rule, **kw)))


b0 = float(np.median([r['pos_rmse'] for r in grid if r['est'] == 'B0']))


def usable(run, est, rule):
    return med(grid, run, est, rule, 'pos_rmse') <= 0.25 * b0 and ndiv(grid, run, est, rule) <= 3


def both(run, rule):
    return usable(run, 'B1', rule) and usable(run, 'B2', rule)


out = []; P = out.append
P(f'B0 (T4, seeds 500-529): median pos {b0:.3f} m')
P('\n## H11-1: R1-failing moderate-fog cells (7): premise = R1 usable (both estimators) in <= 2 cells; criterion = R3b usable in >= 5 of 7')
P('| cell | div B1/B2 R1 | div B1/B2 R3a | div B1/B2 R3b | usable R1 / R3a / R3b | att B1/B2 R3b |')
P('|---|---|---|---|---|---|')
for run in X.GRID_FAIL:
    P(f'| {run} | {ndiv(grid,run,"B1","R1")}/{ndiv(grid,run,"B2","R1")} | {ndiv(grid,run,"B1","R3a")}/{ndiv(grid,run,"B2","R3a")} | {ndiv(grid,run,"B1","R3b")}/{ndiv(grid,run,"B2","R3b")} | {int(both(run,"R1"))} / {int(both(run,"R3a"))} / {int(both(run,"R3b"))} | {med(grid,run,"B1","R3b","att_rmse"):.2f}/{med(grid,run,"B2","R3b","att_rmse"):.2f} |')
n1 = sum(both(r, 'R1') for r in X.GRID_FAIL); n3a = sum(both(r, 'R3a') for r in X.GRID_FAIL); n3b = sum(both(r, 'R3b') for r in X.GRID_FAIL)
P(f'- R1 usable cells: {n1}/7 -> premise {"REPLICATED" if n1 <= 2 else "NOT replicated (H11-1 uninformative)"}')
P(f'- R3b usable cells: {n3b}/7 -> {"SUPPORTED" if n3b >= 5 else "NOT SUPPORTED"} ; R3a usable cells (secondary): {n3a}/7')
P('\n## H11-2a: no harm in the 10 cells where R1 was usable (H10): R3b usable in >= 9 of 10')
n2 = sum(both(r, 'R3b') for r in X.GRID_USABLE)
rat = [max(med(grid, r, e, 'R3b', k) / med(grid, r, e, 'R1', k) for e in ('B1', 'B2') for k in ('pos_rmse', 'att_rmse')) for r in X.GRID_USABLE]
P(f'- R3b usable: {n2}/10 -> {"SUPPORTED" if n2 >= 9 else "NOT SUPPORTED"} ; largest median ratio R3b/R1 over cells: {max(rat):.3f} (cells above 1.1: {sum(x > 1.1 for x in rat)})')
P('\n## H11-2b: no harm on the H8 medium cells (4 trajectories x 4 conditions = 16 cells x B1,B2): R3b divergent seeds <= 2/30 in >= 30 of 32 (cell, estimator) pairs')
tot = ok = 0; worst = 0.0
for t, rows in h8m.items():
    for run in X.H8MED:
        for e in ('B1', 'B2'):
            tot += 1; ok += ndiv(rows, run, e, 'R3b') <= 2
            worst = max(worst, med(rows, run, e, 'R3b', 'pos_rmse') / med(rows, run, e, 'R1', 'pos_rmse'), med(rows, run, e, 'R3b', 'att_rmse') / med(rows, run, e, 'R1', 'att_rmse'))
P(f'- pairs with divergence <= 2: {ok}/{tot} -> {"SUPPORTED" if ok >= 30 else "NOT SUPPORTED"} ; largest median ratio R3b/R1: {worst:.3f}')
P('\n## C0 control: accepted point updates with no active source (max over seeds)')
for run in X.CONTROL:
    P(f'- {run}: ' + ', '.join(f'{rule} {e} {max([r["acc_pt"] for r in sel(grid, run, e, rule)] or [-1])}' for rule in ('R1', 'R3a', 'R3b') for e in ('B1', 'B2')))
P('\n## H11-3 (descriptive): beam-axis survey error (random tilt sigma 0, 1, 2 deg), divergent B1/B2 | median att B1/B2')
P('| cell | axis sigma | R1 | R3a | R3b |')
P('|---|---|---|---|---|')
for run in X.AXIS_CELLS:
    for lv in (0.0, 1.0, 2.0):
        f = 'none' if lv == 0.0 else 'src_axis'
        cells = []
        for rule in ('R1', 'R3a', 'R3b'):
            cells.append(f'{ndiv(axis,run,"B1",rule,factor=f,level=lv)}/{ndiv(axis,run,"B2",rule,factor=f,level=lv)} | {med(axis,run,"B1",rule,"att_rmse",factor=f,level=lv):.2f}/{med(axis,run,"B2",rule,"att_rmse",factor=f,level=lv):.2f}')
        P(f'| {run} | {lv} | ' + ' | '.join(cells) + ' |')
P('\n## Extreme-fog cells (descriptive): divergent B1/B2')
for run in X.GRID_EXTREME:
    P(f'- {run}: R1 {ndiv(grid,run,"B1","R1")}/{ndiv(grid,run,"B2","R1")}, R3a {ndiv(grid,run,"B1","R3a")}/{ndiv(grid,run,"B2","R3a")}, R3b {ndiv(grid,run,"B1","R3b")}/{ndiv(grid,run,"B2","R3b")}')
text = '\n'.join(out); (RES / 'h11_summary.md').write_text(text, encoding='utf-8'); print(text)
