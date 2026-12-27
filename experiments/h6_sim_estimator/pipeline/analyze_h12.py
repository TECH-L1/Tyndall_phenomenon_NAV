"""Aggregate H12 exactly as protocol_h12.md defines. Reads results_h12/h12_T1.json and h12_T4.json."""
import json, pathlib
import numpy as np

RES = pathlib.Path(__file__).parents[1] / 'results_h12'
TR = ['T1', 'T4']
rows = {t: json.load(open(RES / f'h12_{t}.json')) for t in TR}
CONDS = ['medium_repeat2', 'medium_pair_narrow']
FACT = {'src_pos': [0.01, 0.02, 0.05], 'src_axis': [1.0, 2.0, 5.0]}
FILTS = ['F0', 'F1', 'F2', 'F3']


def sel(t, run, est, filt, factor, level):
    return [r for r in rows[t] if r['run'] == run and r['est'] == est and r['filt'] == filt and r['factor'] == factor and abs(r['level'] - level) < 1e-12]


def med(t, run, est, filt, factor, level, key):
    return float(np.median([r[key] for r in sel(t, run, est, filt, factor, level)]))


def ndiv(t, run, est, filt, factor, level):
    return int(sum(r['pos_rmse'] > 0.5 for r in sel(t, run, est, filt, factor, level)))


def holds(filt, factor, level):
    ok = True
    detail = {}
    for t in TR:
        b0 = float(np.median([r['pos_rmse'] for r in rows[t] if r['est'] == 'B0']))
        a = med(t, 'medium_repeat2', 'B1', filt, factor, level, 'pos_rmse') <= 0.25 * b0
        a1 = med(t, 'medium_pair_narrow', 'B1', filt, factor, level, 'att_rmse')
        a2 = med(t, 'medium_pair_narrow', 'B2', filt, factor, level, 'att_rmse')
        b = a2 <= 0.5 * a1
        dmax = max(ndiv(t, run, e, filt, factor, level) for run in CONDS for e in ('B1', 'B2'))
        c = dmax <= 3
        detail[t] = (int(a), int(b), int(c), a2 / a1, dmax)
        ok = ok and a and b and c
    return ok, detail


out = []
P = out.append
P('## H12-0 premise (new seeds 600-629): F0 holds at nominal and fails at src_pos 0.01 m or src_axis 1 deg')
f0n = holds('F0', 'none', 0.0)[0]
f0p = holds('F0', 'src_pos', 0.01)[0]
f0a = holds('F0', 'src_axis', 1.0)[0]
P(f'- F0 nominal holds = {f0n}; F0 src_pos 0.01 holds = {f0p}; F0 src_axis 1 deg holds = {f0a} -> premise {"REPLICATED" if f0n and (not f0p or not f0a) else "NOT replicated"}')
P('\n## holds per filter and setting (flags a,b,c per trajectory : B2/B1 attitude ratio at pair_narrow, max divergent seeds)')
P('| factor | level | F0 | F1 | F2 | F3 |')
P('|---|---|---|---|---|---|')
for factor, lvls in [('none', [0.0])] + list(FACT.items()):
    for lv in lvls:
        cells = []
        for f in FILTS:
            ok, d = holds(f, factor, lv)
            cells.append(f'{"yes" if ok else "NO"} T1 {d["T1"][0]}{d["T1"][1]}{d["T1"][2]} {d["T1"][3]:.2f},{d["T1"][4]} / T4 {d["T4"][0]}{d["T4"][1]}{d["T4"][2]} {d["T4"][3]:.2f},{d["T4"][4]}')
        P(f'| {factor} | {lv} | ' + ' | '.join(cells) + ' |')
P('\n## H12-1: F1 or F2 holds at BOTH src_pos 0.01 m and src_axis 1 deg')
for f in ('F1', 'F2'):
    P(f'- {f}: src_pos 0.01 {holds(f, "src_pos", 0.01)[0]}, src_axis 1.0 {holds(f, "src_axis", 1.0)[0]}')
h1 = any(holds(f, 'src_pos', 0.01)[0] and holds(f, 'src_axis', 1.0)[0] for f in ('F1', 'F2'))
P(f'- -> {"SUPPORTED" if h1 else "NOT SUPPORTED"}')
P('\n## H12-2: tolerance (largest level with all lower tested levels holding) of F1 or F2 exceeds F0 for both factors')
tol = {}
for f in FILTS:
    for factor, lvls in FACT.items():
        last = None
        for lv in lvls:
            if holds(f, factor, lv)[0]:
                last = lv
            else:
                break
        tol[(f, factor)] = last
        P(f'- {f} {factor}: tolerance {last if last is not None else "below lowest tested level"}')


def tv(f, factor):
    return -1 if tol[(f, factor)] is None else tol[(f, factor)]


h2 = all(max(tv('F1', fa), tv('F2', fa)) > tv('F0', fa) for fa in FACT)
P(f'- -> {"SUPPORTED" if h2 else "NOT SUPPORTED"}')
P('\n## H12-3: no harm at nominal (F1, F2, F3 hold at nominal and median pos/att within 1.1 x F0 in every trajectory, condition, estimator cell)')
h3 = True
for f in ('F1', 'F2', 'F3'):
    ok, _ = holds(f, 'none', 0.0)
    worst = max(med(t, run, e, f, 'none', 0.0, k) / med(t, run, e, 'F0', 'none', 0.0, k) for t in TR for run in CONDS for e in ('B1', 'B2') for k in ('pos_rmse', 'att_rmse'))
    P(f'- {f}: holds {ok}, largest ratio to F0 {worst:.3f}')
    h3 = h3 and ok and worst <= 1.1
P(f'- -> {"SUPPORTED" if h3 else "NOT SUPPORTED"}')
P('\n## H12-4 (descriptive): map recovery, median initial -> final map error (F2, F3), B2 at pair_narrow, both trajectories pooled')
for factor, lvls in FACT.items():
    for lv in lvls:
        for f in ('F2', 'F3'):
            rr = [r for t in TR for r in rows[t] if r['filt'] == f and r['factor'] == factor and abs(r['level'] - lv) < 1e-12 and r['est'] == 'B2' and r['run'] == 'medium_pair_narrow']
            pi = np.median([r['map_pos_init'] for r in rr])
            pf = np.median([r['map_pos_final'] for r in rr])
            ai = np.median([r['map_axis_init'] for r in rr])
            af = np.median([r['map_axis_final'] for r in rr])
            P(f'- {factor} {lv} {f}: position {pi*1000:.1f} -> {pf*1000:.1f} mm, axis {ai:.2f} -> {af:.2f} deg')
text = '\n'.join(out)
(RES / 'h12_summary.md').write_text(text, encoding='utf-8')
print(text)
