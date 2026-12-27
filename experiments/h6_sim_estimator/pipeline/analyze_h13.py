"""Aggregate H13 exactly as protocol_h13.md defines. Reads results_h13/h13_T1.json and the offset caches."""
import json, math, pathlib
import numpy as np

RES = pathlib.Path(__file__).parents[1] / 'results_h13'
rows = json.load(open(RES / 'h13_T1.json'))
SIMC = pathlib.Path('C:/2_sim_for_Tyndall/outputs/detections_h13')
MAGS = [0.0, 1.0, 2.0, 3.0, 5.0]
CONDS = ['medium_repeat2', 'medium_pair_narrow']


def sel(run, est, method, dname, mag):
    return [r for r in rows if r['run'] == run and r['est'] == est and r['method'] == method and r['dir'] == dname and abs(r['mag'] - mag) < 1e-9]


def med(run, est, method, dname, mag, key):
    return float(np.median([r[key] for r in sel(run, est, method, dname, mag)]))


def ndiv(run, est, method, dname, mag):
    return int(sum(r['pos_rmse'] > 0.5 for r in sel(run, est, method, dname, mag)))


def dirs(mag):
    return ['none'] if mag == 0 else ['u', 'v']


b0 = float(np.median([r['pos_rmse'] for r in rows if r['est'] == 'B0']))
out = []
P = out.append


def holds(method, mag):
    """(a) medium_repeat2 B1 pos <= 0.25 B0; (b) pair_narrow B2(method)/B1 att <= 0.5; (c) divergent <= 3/30 in both runs; both directions."""
    ok = True
    d = []
    for dn in dirs(mag):
        a = med('medium_repeat2', 'B1', 'M0', dn, mag, 'pos_rmse') <= 0.25 * b0
        a1 = med('medium_pair_narrow', 'B1', 'M0', dn, mag, 'att_rmse')
        a2 = med('medium_pair_narrow', 'B2', method, dn, mag, 'att_rmse')
        b = a2 <= 0.5 * a1
        c = max(ndiv(run, 'B1', 'M0', dn, mag) for run in CONDS) <= 3 and max(ndiv(run, 'B2', method, dn, mag) for run in CONDS) <= 3
        d.append((int(a), int(b), int(c), a2 / a1))
        ok = ok and a and b and c
    return ok, d


P('## H13-0 premise: B1 attitude (pair_narrow) at 5 px offset >= 1.5 x at 0 px, either direction')
a0 = med('medium_pair_narrow', 'B1', 'M0', 'none', 0.0, 'att_rmse')
for dn in ('u', 'v'):
    a5 = med('medium_pair_narrow', 'B1', 'M0', dn, 5.0, 'att_rmse')
    P(f'- dir {dn}: B1 att {a0:.3f} -> {a5:.3f} deg, ratio {a5/a0:.2f}')
prem = any(med('medium_pair_narrow', 'B1', 'M0', dn, 5.0, 'att_rmse') >= 1.5 * a0 for dn in ('u', 'v'))
P(f'- -> premise {"REPLICATED" if prem else "NOT replicated"}')
P('\n## holds per method and offset (flags a,b,c and B2/B1 attitude ratio at pair_narrow, per direction)')
P('| offset px | M0 | M1 |')
P('|---|---|---|')
for mag in MAGS:
    cells = []
    for m in ('M0', 'M1'):
        ok, d = holds(m, mag)
        cells.append(('yes' if ok else 'NO') + ' ' + '; '.join(f'{x[0]}{x[1]}{x[2]} {x[3]:.2f}' for x in d))
    P(f'| {mag:g} | ' + ' | '.join(cells) + ' |')
tol = {}
for m in ('M0', 'M1'):
    last = None
    for mag in MAGS:
        if holds(m, mag)[0]:
            last = mag
        else:
            break
    tol[m] = last
P('\n## H13-1: M0 and M1 hold at 0 px (premise of comparison)')
P(f'- M0 {holds("M0", 0.0)[0]}, M1 {holds("M1", 0.0)[0]}')
P('\n## H13-2: tolerance(M1) > tolerance(M0)')
P(f'- tolerance M0 {tol["M0"]}, M1 {tol["M1"]}')
h2 = tol['M1'] is not None and (tol['M0'] is None or tol['M1'] > tol['M0'])
P(f'- -> {"SUPPORTED" if h2 else "NOT SUPPORTED"}')
P('\n## H13-3 no harm at 0 px: M1 holds at 0 px and M1/M0 median ratio <= 1.1 (position and attitude, both runs)')
worst = max(med(run, 'B2', 'M1', 'none', 0.0, k) / med(run, 'B2', 'M0', 'none', 0.0, k) for run in CONDS for k in ('pos_rmse', 'att_rmse'))
h3 = holds('M1', 0.0)[0] and worst <= 1.1
P(f'- M1 holds {holds("M1", 0.0)[0]}, largest ratio M1/M0 {worst:.3f} -> {"SUPPORTED" if h3 else "NOT SUPPORTED"}')
P('\n## H13-4 (descriptive): |dtheta| of the detected beam angle vs M0 at 0 px, per offset (deg), blobs with a shaft in both')
for method in ('M0', 'M1'):
    for dn in ('u', 'v'):
        row = []
        for mag in MAGS[1:]:
            ds = []
            for run in CONDS:
                c = json.load(open(SIMC / f'{run}.json'))
                base = c['M0|none|0']
                tgt = c[f'{method}|{dn}|{mag:g}']
                for cam in ('left', 'right'):
                    for fa, fb in zip(base[cam], tgt[cam]):
                        for x, y in zip(fa, fb):
                            if x['shaft'] and y['shaft']:
                                dd = (y['shaft']['theta'] - x['shaft']['theta'] + math.pi) % (2 * math.pi) - math.pi
                                ds.append(abs(math.degrees(dd)))
            row.append(f'{mag:g}px median {np.median(ds):.2f} p95 {np.percentile(ds, 95):.2f} n={len(ds)}')
        P(f'- {method} dir {dn}: ' + ' | '.join(row))
P('\n## Medians (pair_narrow attitude B1/B2 in deg; medium_repeat2 B1 position in m; divergent seeds of 30)')
for mag in MAGS:
    for dn in dirs(mag):
        P(f'- {dn} {mag:g}px: B1 att {med("medium_pair_narrow", "B1", "M0", dn, mag, "att_rmse"):.3f}, B2-M0 {med("medium_pair_narrow", "B2", "M0", dn, mag, "att_rmse"):.3f}, B2-M1 {med("medium_pair_narrow", "B2", "M1", dn, mag, "att_rmse"):.3f}; B1 pos {med("medium_repeat2", "B1", "M0", dn, mag, "pos_rmse"):.4f}; divergent B2-M0 {ndiv("medium_pair_narrow", "B2", "M0", dn, mag)}, B2-M1 {ndiv("medium_pair_narrow", "B2", "M1", dn, mag)}')
text = '\n'.join(out)
(RES / 'h13_summary.md').write_text(text, encoding='utf-8')
print(text)
