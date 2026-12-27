"""Aggregate H10 (operating envelope on T4) exactly as protocol_h10.md defines.
Reads results_h10/h10_T4*.json (records from run_h8.py, rule R1, seeds 400-429) and results_h10/texture_T4.csv."""
import csv, glob, json, pathlib
import numpy as np

RES = pathlib.Path(__file__).parents[1] / 'results_h10'
CELLS = {  # (fog, intensity) -> run name
    (0.01, 500): 'env_f010_i0500', (0.01, 1500): 'low_all4', (0.01, 4500): 'env_f010_i4500',
    (0.02, 500): 'env_f020_i0500', (0.02, 1500): 'env_f020_i1500', (0.02, 4500): 'env_f020_i4500',
    (0.04, 500): 'env_f040_i0500', (0.04, 1500): 'medium_repeat2', (0.04, 4500): 'env_f040_i4500',
    (0.08, 500): 'env_f080_i0500', (0.08, 1500): 'env_f080_i1500', (0.08, 4500): 'env_f080_i4500',
    (0.12, 500): 'env_f120_i0500', (0.12, 1500): 'high_all4', (0.12, 4500): 'env_f120_i4500',
    (0.25, 1500): 'env_f0250_i1500', (0.25, 4500): 'env_f0250_i4500',
    (0.5, 1500): 'env_f0500_i1500', (0.5, 4500): 'env_f0500_i4500',
    (1.0, 1500): 'env_f1000_i1500', (1.0, 4500): 'env_f1000_i4500'}
rows = []
for f in sorted(glob.glob(str(RES / 'h10_T4*.json'))):
    rows += json.load(open(f))


def sel(run, est):
    return [r for r in rows if r['run'] == run and r['est'] == est]


def med(run, est, key):
    return float(np.median([r[key] for r in sel(run, est)]))


def ndiv(run, est):
    return int(sum(r['pos_rmse'] > 0.5 for r in sel(run, est)))


b0 = float(np.median([r['pos_rmse'] for r in rows if r['est'] == 'B0']))
b0a = float(np.median([r['att_rmse'] for r in rows if r['est'] == 'B0']))


def usable(run, est):
    return med(run, est, 'pos_rmse') <= 0.25 * b0 and ndiv(run, est) <= 3


out = []; P = out.append
P(f'B0 (T4, medians over seeds): pos {b0:.3f} m, att {b0a:.2f} deg')
P('\n## H10-4 (descriptive) grid: median pos [m] / att [deg] ; divergent /30 ; usable(B1,B2)')
P('| fog | intensity | run | B1 pos/att | B2 pos/att | att ratio B2/B1 | div B1/B2 | usable B1/B2 |')
P('|---|---|---|---|---|---|---|---|')
for (fog, it), run in sorted(CELLS.items()):
    if not sel(run, 'B1'):
        P(f'| {fog} | {it} | {run} | (missing) | | | | |'); continue
    p1, a1, p2, a2 = med(run, 'B1', 'pos_rmse'), med(run, 'B1', 'att_rmse'), med(run, 'B2', 'pos_rmse'), med(run, 'B2', 'att_rmse')
    P(f'| {fog} | {it} | {run} | {p1:.3f} / {a1:.2f} | {p2:.3f} / {a2:.2f} | {a2/a1:.3f} | {ndiv(run,"B1")}/{ndiv(run,"B2")} | {int(usable(run,"B1"))}/{int(usable(run,"B2"))} |')
P('\n## H10-1 texture death (off-map renders): corners_f100 at fog 1.0 <= 0.5 x corners_f100 at fog 0')
tex = {r['run']: r for r in csv.DictReader(open(RES / 'texture_T4.csv'))}
base = float(tex['gate0']['corners_f100'])
for run, r in sorted(tex.items(), key=lambda kv: float(kv[1]['fog'])):
    P(f'- {run}: fog {float(r["fog"]):g}, corners_f100 {r["corners_f100"]} ({float(r["corners_f100"])/base:.2f} x fog-0), frac_alive_at_399 {float(r["frac_alive_at_399"]):.3f}, median survival {r["median_survival_frames"]}')
top = [r for r in tex.values() if abs(float(r['fog']) - 1.0) < 1e-9]
h1 = bool(top) and float(top[0]['corners_f100']) <= 0.5 * base
P(f'- -> {"SUPPORTED" if h1 else "NOT SUPPORTED"} (fog 1.0 corners {top[0]["corners_f100"] if top else "n/a"} vs {base:.0f})')
P('\n## H10-2 operating region: fog <= 0.04 x 3 intensities (9 cells), B1 and B2 both usable in >= 8 of 9 cells')
c9 = [(fog, it) for fog in (0.01, 0.02, 0.04) for it in (500, 1500, 4500)]
n2 = sum(usable(CELLS[c], 'B1') and usable(CELLS[c], 'B2') for c in c9)
P(f'- cells with both usable: {n2}/9 -> {"SUPPORTED" if n2 >= 8 else "NOT SUPPORTED"}')
P('\n## H10-3 texture-dead regime: at the lowest fog in {0.25, 0.5, 1.0} where texture corners <= 0.5 x fog-0, B1 usable in at least one intensity')
dead = [f for f in (0.25, 0.5, 1.0) for r in tex.values() if abs(float(r['fog']) - f) < 1e-9 and float(r['corners_f100']) <= 0.5 * base]
if not dead:
    P('- texture not dead within the tested range: H10-3 not evaluable')
else:
    fstar = min(dead); ok = any(usable(CELLS[(fstar, it)], 'B1') for it in (1500, 4500) if (fstar, it) in CELLS)
    P(f'- F* = {fstar}: B1 usable in some intensity = {ok} -> {"SUPPORTED" if ok else "NOT SUPPORTED"}')
text = '\n'.join(out); (RES / 'h10_summary.md').write_text(text, encoding='utf-8'); print(text)
