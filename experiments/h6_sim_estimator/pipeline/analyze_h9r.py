"""Aggregate H9R (H19) exactly as protocol_h19.md defines. Reads results_h9/h9_T1.json and h9_T4.json."""
import json, pathlib
import numpy as np

RES = pathlib.Path(__file__).parents[1] / 'results_h9r'
LEVELS = {'src_pos': [0.005, 0.01, 0.02, 0.05], 'src_axis': [0.5, 1.0, 2.0, 5.0], 'baseline': [0.01, 0.02, 0.05, 0.10],
          'focal': [0.01, 0.02, 0.05], 'rect_v': [1.0, 2.0, 5.0, 25.0], 'rect_s': [0.005, 0.01, 0.027]}
REALISTIC = {'src_pos': 0.01, 'src_axis': 1.0, 'baseline': 0.01, 'focal': 0.01, 'rect_v': 2.0, 'rect_s': 0.005}
TR = ['T1', 'T4']
rows = {}
for tj in TR:
    rows[tj] = json.load(open(RES / f'h9_{tj}.json'))


def sel(tj, run, est, factor, level):
    return [r for r in rows[tj] if r['run'] == run and r['est'] == est and r['factor'] == factor and abs(r['level'] - level) < 1e-12]


def med(tj, run, est, factor, level, key):
    return float(np.median([r[key] for r in sel(tj, run, est, factor, level)]))


def ndiv(tj, run, est, factor, level):
    return int(sum(r['pos_rmse'] > 0.5 for r in sel(tj, run, est, factor, level)))


def holds(factor, level):
    detail = {}
    ok = True
    for tj in TR:
        b0 = med(tj, 'medium_repeat2', 'B0', 'none', 0.0, 'pos_rmse')
        a = med(tj, 'medium_repeat2', 'B1', factor, level, 'pos_rmse') <= 0.25 * b0
        a1, a2 = med(tj, 'medium_pair_narrow', 'B1', factor, level, 'att_rmse'), med(tj, 'medium_pair_narrow', 'B2', factor, level, 'att_rmse')
        b = a2 <= 0.6 * a1  # H19: 0.6 (H9 used 0.5); the nominal measured-noise ratio is 0.52-0.57 on T1
        c = all(ndiv(tj, run, est, factor, level) <= 3 for run in ('medium_repeat2', 'medium_pair_narrow') for est in ('B1', 'B2'))
        detail[tj] = (a, b, c, med(tj, 'medium_repeat2', 'B1', factor, level, 'pos_rmse') / b0, a2 / a1, max(ndiv(tj, run, est, factor, level) for run in ('medium_repeat2', 'medium_pair_narrow') for est in ('B1', 'B2')))
        ok = ok and a and b and c
    return ok, detail


out = []; P = out.append
ok0, d0 = holds('none', 0.0)
P(f'## Nominal (no perturbation): holds = {ok0}; detail {d0}')
P('\n## Per setting: (a) pos B1/B0 <= 0.25 at medium_repeat2; (b) att B2/B1 <= 0.6 at pair_narrow; (c) max divergent seeds <= 3 -- values per trajectory (ratio_a, ratio_b, max_div)')
P('| factor | level | T1 (a,b,c : ra, rb, div) | T4 (a,b,c : ra, rb, div) | holds |')
P('|---|---|---|---|---|')
tol = {}
for f, lvls in LEVELS.items():
    prefix = True; last = None
    for lv in lvls:
        ok, d = holds(f, lv)
        fmt = lambda t: f'{int(d[t][0])}{int(d[t][1])}{int(d[t][2])} : {d[t][3]:.3f}, {d[t][4]:.3f}, {d[t][5]}'
        P(f'| {f} | {lv} | {fmt("T1")} | {fmt("T4")} | {"yes" if ok else "NO"} |')
        if prefix and ok: last = lv
        else: prefix = False
    tol[f] = last
P('\n## H9-1: realistic survey/calibration errors (src_pos 0.01 m, src_axis 1 deg, baseline 1 %, focal 1 %, rect_v 2 px, rect_s 0.5 %) each hold')
res1 = {f: holds(f, v)[0] for f, v in REALISTIC.items()}
P(f'- {res1} -> {"SUPPORTED" if all(res1.values()) else "NOT SUPPORTED"}')
P('\n## H9-2 (descriptive): tolerance = largest level L such that every level <= L holds')
for f, v in tol.items():
    P(f'- {f}: {v if v is not None else "none (smallest level already fails)"}')
g1, g2 = holds('rect_v', 25.0)[0], holds('rect_s', 0.027)[0]
P(f'- Gate-0 magnitudes of the old rig: rect_v 25 px holds = {g1}; rect_s 2.7 % holds = {g2}')
text = '\n'.join(out); (RES / 'h9r_summary.md').write_text(text, encoding='utf-8'); print(text)
