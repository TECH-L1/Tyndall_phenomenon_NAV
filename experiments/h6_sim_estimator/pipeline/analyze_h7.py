"""Aggregate H7 exactly as protocol_h7.md defines. Reads results_h7/*.json."""
import glob, json, pathlib
import numpy as np

RES = pathlib.Path(__file__).parents[1] / 'results_h7'
rows = []
for f in sorted(glob.glob(str(RES / 'h7_*.json'))):
    rows += json.load(open(f))
MEDIUM = ['medium_repeat2', 'medium_pair_wide', 'medium_pair_narrow', 'medium_missing1', 'medium_missing2', 'medium_missing3', 'medium_missing4']
DIV = 0.5


def sel(rule, run, est, scale=1.0):
    return [r for r in rows if r['rule'] == rule and r['run'] == run and r['est'] == est and r['scale'] == scale]


def ndiv(rule, run, est, scale=1.0):
    return int(sum(r['pos_rmse'] > DIV for r in sel(rule, run, est, scale)))


def med(rule, run, est, key, scale=1.0):
    return float(np.median([r[key] for r in sel(rule, run, est, scale)]))


out = []
P = out.append
P('## H7-0 replication of the problem (R0 on fresh seeds 100-129): divergent seeds summed over 7 medium conditions x (B1, B2); criterion >= 16')
tot0 = sum(ndiv('R0', r, e) for r in MEDIUM for e in ('B1', 'B2'))
P(f'- R0 total = {tot0} -> {"MET" if tot0 >= 16 else "NOT MET"}')
P('\n## Divergent seeds (pos RMSE > 0.5 m) per cell, fresh seeds')
P('| run | est | R0 | R1 | R2 |')
P('|---|---|---|---|---|')
for run in MEDIUM + ['high_all4', 'low_all4', 'clear_all4']:
    for est in ('B1', 'B2'):
        P(f'| {run} | {est} | {ndiv("R0", run, est)} | {ndiv("R1", run, est)} | {ndiv("R2", run, est)} |')
P('\n## H7-1: every one of the 14 medium cells has <= 2/30 divergent seeds')
for rule in ('R1', 'R2'):
    cells = [(r, e, ndiv(rule, r, e)) for r in MEDIUM for e in ('B1', 'B2')]
    ok = all(c[2] <= 2 for c in cells)
    P(f'- {rule}: max cell = {max(c[2] for c in cells)}, cells above 2: {[c for c in cells if c[2] > 2]} -> {"SUPPORTED" if ok else "NOT SUPPORTED"}')
P('\n## H7-2: no accuracy harm (median over 30 fresh seeds, R/R0 <= 1.1) in clear, low, medium_repeat2')
for rule in ('R1', 'R2'):
    bad = []
    for run in ('clear_all4', 'low_all4', 'medium_repeat2'):
        for est in ('B1', 'B2'):
            for key in ('pos_rmse', 'att_rmse'):
                ratio = med(rule, run, est, key) / med('R0', run, est, key)
                if ratio > 1.1:
                    bad.append((run, est, key, round(ratio, 3)))
    P(f'- {rule}: cells with ratio > 1.1: {bad} -> {"SUPPORTED" if not bad else "NOT SUPPORTED"}')
P('\n## H7-3: high_all4, R2 has <= 5/30 divergent seeds for both B1 and B2')
c = [ndiv('R2', 'high_all4', e) for e in ('B1', 'B2')]
P(f'- R2: B1 {c[0]}, B2 {c[1]} -> {"SUPPORTED" if max(c) <= 5 else "NOT SUPPORTED"}; R1 (reported): B1 {ndiv("R1","high_all4","B1")}, B2 {ndiv("R1","high_all4","B2")}; R0: B1 {ndiv("R0","high_all4","B1")}, B2 {ndiv("R0","high_all4","B2")}')
P('\n## H7-4 (descriptive): initial error doubled (0.10 m, 2 deg, prior doubled), divergent seeds')
P('| run | est | R0 | R1 | R2 |')
P('|---|---|---|---|---|')
for run in ('medium_repeat2', 'high_all4'):
    for est in ('B1', 'B2'):
        P(f'| {run} | {est} | {ndiv("R0", run, est, 2.0)} | {ndiv("R1", run, est, 2.0)} | {ndiv("R2", run, est, 2.0)} |')
P('\n## C0 control: accepted point updates with no active source (max over seeds)')
for rule in ('R0', 'R1', 'R2'):
    P(f'- {rule}: ' + ', '.join(f'{run} {est} {max([r["acc_pt"] for r in sel(rule, run, est)] or [-1])}' for run in ('gate0', 'medium_off') for est in ('B1', 'B2')))
P('\n## Medians (pos m / att deg) for reference, fresh seeds')
P('| run | est | R0 | R1 | R2 |')
P('|---|---|---|---|---|')
for run in MEDIUM + ['high_all4', 'low_all4', 'clear_all4']:
    for est in ('B1', 'B2'):
        P(f'| {run} | {est} | ' + ' | '.join(f'{med(rl, run, est, "pos_rmse"):.3f} / {med(rl, run, est, "att_rmse"):.2f}' for rl in ('R0', 'R1', 'R2')) + ' |')
text = '\n'.join(out)
(RES / 'h7_summary.md').write_text(text, encoding='utf-8')
print(text)
