"""Recompute every number quoted in the abstract (paper/PLANS_초록_최종_산란매질_빔관측.md, section 2) from the result files.
Basis (2026-10-13): measured ADIS16448 IMU noise with a matched filter Q (H15R, H16, H17, H18, H19). The earlier version, written for the original IMU noise
model, is verify_abstract_legacy_original_noise.py. Each line: claim | recomputed value | PASS/FAIL. Run: python -I verify_abstract.py"""
import json, math, pathlib, re, sys
import numpy as np

EXP = pathlib.Path(__file__).parents[1]
TR = ['T1', 'T2', 'T3', 'T4']
res = []


def check(name, value, lo=None, hi=None, exact=None, fmt='{:.4g}'):
    ok = True
    if lo is not None:
        ok &= value >= lo
    if hi is not None:
        ok &= value <= hi
    if exact is not None:
        ok &= (value == exact)
    res.append((name, fmt.format(value), 'PASS' if ok else 'FAIL'))


# ---------------- H15R part A (seeds 200-229, measured noise, matched Q, R1)
h15r = json.load(open(EXP / 'results_h15r' / 'h15r.json'))


def mA(t, run, e, key, q='matched', rule='R1'):
    return float(np.median([r[key] for r in h15r if r['part'] == 'A' and r['traj'] == t and r['run'] == run and r['est'] == e and r['qmode'] == q and r['rule'] == rule]))


def nA(t, run, e, q='matched', rule='R1'):
    return sum(r['pos_rmse'] > 0.5 for r in h15r if r['part'] == 'A' and r['traj'] == t and r['run'] == run and r['est'] == e and r['qmode'] == q and r['rule'] == rule)


b0p = [mA(t, 'medium_repeat2', 'B0', 'pos_rmse') for t in TR]
b0a = [mA(t, 'medium_repeat2', 'B0', 'att_rmse') for t in TR]
check('inertial-only position median min (claim 1.9)', min(b0p), lo=1.85, hi=1.95)
check('inertial-only position median max (claim 2.0)', max(b0p), lo=1.95, hi=2.05)
check('inertial-only attitude median min (claim 0.92)', min(b0a), lo=0.915, hi=0.925)
check('inertial-only attitude median max (claim 0.94)', max(b0a), lo=0.935, hi=0.945)
cells12 = [(t, r) for t in TR for r in ('clear_all4', 'low_all4', 'medium_repeat2')]
b1 = [mA(t, r, 'B1', 'pos_rmse') for t, r in cells12]
check('points-only position median min (claim 0.002)', min(b1), lo=0.0015, hi=0.0025)
check('points-only position median max (claim 0.023)', max(b1), lo=0.0225, hi=0.0235)
rat = [mA(t, r, 'B1', 'pos_rmse') / mA(t, 'medium_repeat2', 'B0', 'pos_rmse') for t, r in cells12]
check('points-only as percent of inertial-only, min (claim 0.1)', 100 * min(rat), lo=0.05, hi=0.15)
check('points-only as percent of inertial-only, max (claim 1.2)', 100 * max(rat), lo=1.15, hi=1.25)
pairs = [(t, r) for t in TR for r in ('medium_pair_wide', 'medium_pair_narrow')]
gain = [mA(t, r, 'B1', 'att_rmse') / mA(t, r, 'B2', 'att_rmse') for t, r in pairs]
check('beam gain factor, 8 combinations, min (claim 1.9)', min(gain), lo=1.85, hi=1.95)
check('beam gain factor, 8 combinations, max (claim 6.6)', max(gain), lo=6.55, hi=6.65)
check('example B1 attitude T3 narrow (claim 2.6)', mA('T3', 'medium_pair_narrow', 'B1', 'att_rmse'), lo=2.55, hi=2.65)
check('example B2 attitude T3 narrow (claim 0.39)', mA('T3', 'medium_pair_narrow', 'B2', 'att_rmse'), lo=0.385, hi=0.395)
M = ['medium_repeat2', 'medium_pair_wide', 'medium_pair_narrow', 'medium_missing3']
r0 = sum(nA(t, r, e, rule='R0') for t in TR for r in M for e in ('B1', 'B2'))
n_r0 = sum(1 for x in h15r if x['part'] == 'A' and x['qmode'] == 'matched' and x['rule'] == 'R0' and x['run'] in M)
check('R0 divergent runs (claim 78)', r0, exact=78, fmt='{}')
check('R0 runs total (claim 960)', n_r0, exact=960, fmt='{}')
r1max = max(nA(t, r, e) for t in TR for r in M for e in ('B1', 'B2'))
check('R1 divergent runs, max over 32 conditions (claim 1 of 30)', r1max, exact=1, fmt='{}')

# ---------------- H15R part B (seeds 900-929, sigma_px sweep, matched Q)


def nB(t, run, e, sg):
    return sum(r['pos_rmse'] > 0.5 for r in h15r if r['part'] == 'B' and r['traj'] == t and r['run'] == run and r['est'] == e and abs(r['sig'] - sg) < 1e-9)


def mB(t, run, e, sg, key):
    return float(np.median([r[key] for r in h15r if r['part'] == 'B' and r['traj'] == t and r['run'] == run and r['est'] == e and abs(r['sig'] - sg) < 1e-9]))


cb = [(t, e) for t in TR for e in ('B1', 'B2')]
d1 = [nB(t, 'high_all4', e, 1.0) for t, e in cb]
bad = [x for x in d1 if x > 3]
check('sigma 1 px high fog: cells with more than 3 of 30 divergent (claim 6 of 8)', len(bad), exact=6, fmt='{}')
check('sigma 1 px high fog: divergent runs in those cells, min (claim 4)', min(bad), exact=4, fmt='{}')
check('sigma 1 px high fog: divergent runs in those cells, max (claim 14)', max(bad), exact=14, fmt='{}')
trajs_bad = len({t for (t, e), x in zip(cb, d1) if x > 3})
check('sigma 1 px high fog: trajectories with such cells (claim three of four)', trajs_bad, exact=3, fmt='{}')
check('sigma 3 px high fog: divergent runs, max over 8 cells (claim none)', max(nB(t, 'high_all4', e, 3.0) for t, e in cb), exact=0, fmt='{}')
lm = [(t, run, e) for t in TR for run in ('low_all4', 'medium_repeat2') for e in ('B1', 'B2')]
ratt = [mB(t, run, e, 3.0, 'att_rmse') / mB(t, run, e, 1.0, 'att_rmse') for t, run, e in lm]
check('sigma 3 px cost: attitude ratio in low and medium fog, max (claim 1.4)', max(ratt), lo=1.35, hi=1.45)
_hd = (EXP / 'results_posthoc' / 'highfog_diag.md').read_text(encoding='utf-8')
_m = re.search(r'\| high_all4 \| [0-9]+ % \| ([0-9.]+) \|', _hd)
check('detected center offset in high fog, median pixels (claim 2.3)', float(_m.group(1)), lo=2.25, hi=2.35)

# ---------------- H16 (seeds 1100-1129): centre-offset sensitivity of the current beam method (setting A), T1 medium_pair_narrow
h16 = json.load(open(EXP / 'results_h16' / 'h16.json'))


def r16(dname, mag):
    def med_(est):
        return float(np.median([r['att_rmse'] for r in h16 if r['part'] == 2 and r['traj'] == 'T1' and r['run'] == 'medium_pair_narrow' and r['est'] == est and r['setting'] == 'A' and r['dir'] == dname and abs(r['mag'] - mag) < 1e-9]))
    return med_('B2') / med_('B1')


check('centre shift 0 px: beam attitude ratio (claim 0.57)', r16('none', 0.0), lo=0.565, hi=0.575)
check('centre shift 1 px: beam attitude ratio (claim 0.88)', r16('u', 1.0), lo=0.875, hi=0.885)
check('centre shift 2 px: beam attitude ratio above 1 (claim 1.2)', r16('u', 2.0), lo=1.15, hi=1.25)

# ---------------- H19 (seeds 1400-1429): survey tolerances


def m19(t, run, e, factor, level, key):
    rows = json.load(open(EXP / 'results_h9r' / f'h9_{t}.json'))
    return float(np.median([r[key] for r in rows if r['run'] == run and r['est'] == e and r['factor'] == factor and abs(r['level'] - level) < 1e-12]))


def rb19(t, factor, level):
    return m19(t, 'medium_pair_narrow', 'B2', factor, level, 'att_rmse') / m19(t, 'medium_pair_narrow', 'B1', factor, level, 'att_rmse')


check('survey: nominal beam attitude ratio T1 (claim 0.50)', rb19('T1', 'none', 0.0), lo=0.495, hi=0.505)
check('survey: source position error 5 mm, beam attitude ratio T1 (claim 0.70)', rb19('T1', 'src_pos', 0.005), lo=0.695, hi=0.705)
check('survey: beam axis error 0.5 deg holds on T1 (ratio <= 0.6)', rb19('T1', 'src_axis', 0.5), hi=0.6)
check('survey: beam axis error 0.5 deg holds on T4 (ratio <= 0.6)', rb19('T4', 'src_axis', 0.5), hi=0.6)
check('survey: beam axis error 1 deg fails on T1 (ratio > 0.6)', rb19('T1', 'src_axis', 1.0), lo=0.6001)

# ---------------- H17 (seeds 1200-1229): larger amplitude T5 and faster T6
h17 = json.load(open(EXP / 'results_h17' / 'h17.json'))


def m17(t, run, e, key):
    return float(np.median([r[key] for r in h17 if r['traj'] == t and r['run'] == run and r['est'] == e and r['rule'] == 'R1']))


g17 = [m17(t, r, 'B1', 'att_rmse') / m17(t, r, 'B2', 'att_rmse') for t in ('T5', 'T6') for r in ('medium_pair_wide', 'medium_pair_narrow')]
check('larger and faster trajectories: beam gain factor min (claim 1.8)', min(g17), lo=1.75, hi=1.85)
check('larger and faster trajectories: beam gain factor max (claim 6.0)', max(g17), lo=5.95, hi=6.05)
sys.path.insert(0, 'C:/2_sim_for_Tyndall/scripts')
import traj_lib as TL
w = max(np.linalg.norm(np.gradient(np.array([TL.pose('T6', t_)[3:] for t_ in np.arange(0, 20.001, 0.01)]), 0.01, axis=0), axis=1))
check('T6 peak angular rate in deg/s (claim 15)', math.degrees(w), lo=14.5, hi=15.5)

# ---------------- H18 (seeds 1300-1329): layout L2
h18 = json.load(open(EXP / 'results_h18' / 'h18.json'))


def m18(t, run, e, key):
    return float(np.median([r[key] for r in h18 if r['traj'] == t and r['run'] == run and r['est'] == e]))


a18 = [m18(t, 'L2_medium_all4', 'B1', 'att_rmse') for t in TR]
check('layout L2, four sources, points-only attitude median min (claim 0.13)', min(a18), lo=0.125, hi=0.135)
check('layout L2, four sources, points-only attitude median max (claim 0.31)', max(a18), lo=0.305, hi=0.315)
f4 = [m18(t, 'L2_medium_all4', 'B1', 'att_rmse') / m18(t, 'L2_medium_all4', 'B2', 'att_rmse') for t in TR]
check('layout L2, four sources, beam gain factor min (claim 0.9)', min(f4), lo=0.85, hi=0.95)
check('layout L2, four sources, beam gain factor max (claim 1.0)', max(f4), lo=0.95, hi=1.05)
fb = [m18(t, 'L2_medium_pair_b', 'B1', 'att_rmse') / m18(t, 'L2_medium_pair_b', 'B2', 'att_rmse') for t in TR]
check('layout L2, far pair, beam gain factor min (claim 1.6)', min(fb), lo=1.55, hi=1.65)
check('layout L2, far pair, beam gain factor max (claim 3.6)', max(fb), lo=3.55, hi=3.65)
fa = [m18(t, 'L2_medium_pair_a', 'B1', 'att_rmse') / m18(t, 'L2_medium_pair_a', 'B2', 'att_rmse') for t in TR]
check('layout L2, near pair, beam gain factor min (claim 0.8)', min(fa), lo=0.75, hi=0.85)
check('layout L2, near pair, beam gain factor max (claim 1.3)', max(fa), lo=1.25, hi=1.35)

w_ = max(len(r[0]) for r in res)
for n, v, s in res:
    print(f'{s:4s} | {n:{w_}s} | {v}')
print(f'\n{sum(r[2] == "PASS" for r in res)} PASS, {sum(r[2] == "FAIL" for r in res)} FAIL of {len(res)}')
