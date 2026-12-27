# LEGACY (2026-10-13): checks the abstract as it was written for the original IMU noise model (constant bias + white noise). Superseded by verify_abstract.py.
"""Recompute every number quoted in the abstract (paper/PLANS27_초록_초안.md, section 2) from the result files.
Each line: claim | recomputed value | PASS/FAIL. Run: python -I verify_abstract.py"""
import csv, glob, json, pathlib
import numpy as np

EXP = pathlib.Path(__file__).parents[1]
h8 = []
for f in glob.glob(str(EXP / 'results_h8' / 'h8_*.json')):
    h8 += json.load(open(f))
h9 = {tj: json.load(open(EXP / 'results_h9' / f'h9_{tj}.json')) for tj in ('T1', 'T4')}
h10 = []
for f in glob.glob(str(EXP / 'results_h10' / 'h10_T4*.json')):
    h10 += json.load(open(f))
TR = ['T1', 'T2', 'T3', 'T4']
res = []


def check(name, value, lo=None, hi=None, exact=None, fmt='{:.4g}'):
    ok = True
    if lo is not None: ok &= value >= lo
    if hi is not None: ok &= value <= hi
    if exact is not None: ok &= (value == exact)
    res.append((name, fmt.format(value), 'PASS' if ok else 'FAIL'))


def m(traj, rule, run, est, key):
    return float(np.median([r[key] for r in h8 if r['traj'] == traj and r['rule'] == rule and r['run'] == run and r['est'] == est]))


def nd(traj, rule, run, est):
    return sum(r['pos_rmse'] > 0.5 for r in h8 if r['traj'] == traj and r['rule'] == rule and r['run'] == run and r['est'] == est)


# --- results paragraph 1
b0p = [m(t, 'R1', 'clear_all4', 'B0', 'pos_rmse') for t in TR]; b0a = [m(t, 'R1', 'clear_all4', 'B0', 'att_rmse') for t in TR]
check('B0 position median min >= 0.41 (claim 0.41-0.49)', min(b0p), lo=0.405, hi=0.415)
check('B0 position median max (claim 0.49)', max(b0p), lo=0.485, hi=0.495)
check('B0 attitude median min (claim 0.71)', min(b0a), lo=0.705, hi=0.715)
check('B0 attitude median max (claim 0.72)', max(b0a), lo=0.715, hi=0.725)
pos = [m(t, 'R1', r, 'B1', 'pos_rmse') for t in TR for r in ('clear_all4', 'low_all4', 'medium_repeat2')]
check('B1 position clear/low/medium min (claim 0.002)', min(pos), lo=0.0015, hi=0.0025)
check('B1 position clear/low/medium max (claim 0.022)', max(pos), lo=0.0215, hi=0.0225)
ratios = [m(t, 'R1', r, 'B1', 'pos_rmse') / m(t, 'R1', r, 'B0', 'pos_rmse') for t in TR for r in ('clear_all4', 'low_all4', 'medium_repeat2')]
check('B1/B0 position ratio min (claim 0.4 percent)', min(ratios) * 100, lo=0.35, hi=0.45)
check('B1/B0 position ratio max (claim 4.5 percent)', max(ratios) * 100, lo=4.4, hi=4.6)
check('number of cells (claim twelve)', len(ratios), exact=12, fmt='{}')
ca = [m(t, 'R1', 'clear_all4', 'B1', 'att_rmse') for t in TR]; ma = [m(t, 'R1', 'medium_repeat2', 'B1', 'att_rmse') for t in TR]
check('B1 attitude clear min (claim 0.12)', min(ca), lo=0.115, hi=0.125); check('B1 attitude clear max (claim 0.22)', max(ca), lo=0.215, hi=0.225)
check('B1 attitude medium min (claim 0.50)', min(ma), lo=0.495, hi=0.505); check('B1 attitude medium max (claim 0.91)', max(ma), lo=0.905, hi=0.915)
# center offsets (first trajectory, luminance detector, results_posthoc)
txt = (EXP / 'results_posthoc' / 'posthoc_summary.md').read_text(encoding='utf-8')
for key, claim in (('clear_all4', 0.8), ('medium_repeat2', 3.0), ('high_all4', 5.5)):
    line = [l for l in txt.splitlines() if l.startswith(f'| {key} | left')][0]
    val = float(line.split('|')[-2])
    check(f'center offset RMS {key} (claim {claim})', val, lo=claim - 0.06, hi=claim + 0.06)
# beam attitude benefit
att = [m(t, 'R1', r, 'B2', 'att_rmse') / m(t, 'R1', r, 'B1', 'att_rmse') for t in TR for r in ('medium_pair_wide', 'medium_pair_narrow')]
check('B2/B1 attitude ratio min (claim 1/10)', min(att), lo=0.095, hi=0.105); check('B2/B1 attitude ratio max (claim 1/2.4 = 0.417)', max(att), lo=0.41, hi=0.42)
check('cells (claim eight)', len(att), exact=8, fmt='{}')
check('T3 narrow B1 attitude (claim 2.5)', m('T3', 'R1', 'medium_pair_narrow', 'B1', 'att_rmse'), lo=2.45, hi=2.55)
check('T3 narrow B2 attitude (claim 0.25)', m('T3', 'R1', 'medium_pair_narrow', 'B2', 'att_rmse'), lo=0.245, hi=0.255)
pr = [m(t, 'R1', r, 'B2', 'pos_rmse') / m(t, 'R1', r, 'B1', 'pos_rmse') for t in TR for r in ('medium_pair_wide', 'medium_pair_narrow')]
check('B2/B1 position ratio min (claim 0.08)', min(pr), lo=0.075, hi=0.09); check('B2/B1 position ratio max (claim 1.3)', max(pr), lo=1.29, hi=1.33)
# association rule
M4 = ['medium_repeat2', 'medium_pair_wide', 'medium_pair_narrow', 'medium_missing3']
r0 = sum(nd(t, 'R0', r, e) for t in TR for r in M4 for e in ('B1', 'B2')); r1max = max(nd(t, 'R1', r, e) for t in TR for r in M4 for e in ('B1', 'B2'))
check('baseline divergent runs over 32 cells (claim 130)', r0, exact=130, fmt='{}'); check('rule max divergent per cell (claim <= 2)', r1max, hi=2, fmt='{}')
check('runs in 32 cells x 30 seeds (claim 960)', 32 * 30, exact=960, fmt='{}')
# high fog
hi_div = [nd(t, 'R1', 'high_all4', e) for t in TR for e in ('B1', 'B2')]
check('high fog divergent min over trajectories T1,T3,T4 (claim 9)', min(nd(t, 'R1', 'high_all4', e) for t in ('T1', 'T3', 'T4') for e in ('B1', 'B2')), exact=9, fmt='{}')
check('high fog divergent max (claim 20)', max(hi_div), exact=20, fmt='{}')
check('T4 high B1 position (claim 2.4)', m('T4', 'R1', 'high_all4', 'B1', 'pos_rmse'), lo=2.35, hi=2.45)
check('T4 high B2 position (claim 1.3)', m('T4', 'R1', 'high_all4', 'B2', 'pos_rmse'), lo=1.25, hi=1.35)
check('T4 B0 position (claim 0.46)', m('T4', 'R1', 'high_all4', 'B0', 'pos_rmse'), lo=0.455, hi=0.465)
# controls
acc = max(r['acc_pt'] for r in h8 if r['run'] in ('gate0', 'medium_off') and r['est'] in ('B1', 'B2'))
check('accepted updates with sources off (claim 0)', acc, exact=0, fmt='{}')
# single-seed divergence in clear/low
seeds = {(r['traj'], r['run'], r['seed']) for r in h8 if r['rule'] == 'R1' and r['est'] == 'B1' and r['run'] in ('clear_all4', 'low_all4') and r['pos_rmse'] > 0.5}
check('clear/low divergent seeds (claim one seed 226, three trajectories)', len({s[2] for s in seeds}), exact=1, fmt='{}')
check('trajectories with a clear-fog divergent seed (claim three)', len({s[0] for s in seeds if s[1] == 'clear_all4'}), exact=3, fmt='{}')
# H9
def h9m(tj, run, est, factor, level, key):
    return float(np.median([r[key] for r in h9[tj] if r['run'] == run and r['est'] == est and r['factor'] == factor and abs(r['level'] - level) < 1e-12]))
def h9d(tj, run, est, factor, level):
    return sum(r['pos_rmse'] > 0.5 for r in h9[tj] if r['run'] == run and r['est'] == est and r['factor'] == factor and abs(r['level'] - level) < 1e-12)
check('T1 axis 1 deg: B2/B1 attitude ratio > 0.5 (claim benefit lost)', h9m('T1', 'medium_pair_narrow', 'B2', 'src_axis', 1.0, 'att_rmse') / h9m('T1', 'medium_pair_narrow', 'B1', 'src_axis', 1.0, 'att_rmse'), lo=0.5001)
check('T4 position 1 cm: max divergent over cells (claim 6)', max(h9d('T4', run, e, 'src_pos', 0.01) for run in ('medium_repeat2', 'medium_pair_narrow') for e in ('B1', 'B2')), exact=6, fmt='{}')
for f, lvl in (('baseline', 0.10), ('focal', 0.02), ('rect_v', 2.0)):
    ok = all(h9d(tj, run, e, f, lvl) <= 3 for tj in ('T1', 'T4') for run in ('medium_repeat2', 'medium_pair_narrow') for e in ('B1', 'B2'))
    res.append((f'tolerated {f} {lvl}: divergence <= 3 on both trajectories', str(ok), 'PASS' if ok else 'FAIL'))
# H10
tex = {r['run']: r for r in csv.DictReader(open(EXP / 'results_h10' / 'texture_T4.csv'))}
check('corners clear (claim 140)', float(tex['gate0']['corners_f100']), exact=140, fmt='{:.0f}'); check('corners at density 1.0 (claim 140)', float(tex['envoff_f1000']['corners_f100']), exact=140, fmt='{:.0f}')
check('survival clear percent (claim 31)', float(tex['gate0']['frac_alive_at_399']) * 100, lo=30.9, hi=31.9); check('survival at 1.0 percent (claim 29)', float(tex['envoff_f1000']['frac_alive_at_399']) * 100, lo=28.8, hi=29.8)
check('fog ratio 1.0 / 0.04 (claim 25)', 1.0 / 0.04, exact=25.0)
def h10m(run, est, key): return float(np.median([r[key] for r in h10 if r['run'] == run and r['est'] == est]))
rat500 = [h10m(r, 'B2', 'att_rmse') / h10m(r, 'B1', 'att_rmse') for r in ('env_f010_i0500', 'env_f020_i0500', 'env_f040_i0500', 'env_f080_i0500', 'env_f120_i0500')]
check('intensity 500 attitude ratio min (claim 0.76)', min(rat500), lo=0.755, hi=0.765); check('intensity 500 attitude ratio max (claim 1.1)', max(rat500), lo=1.1, hi=1.12)
d = lambda run, e: sum(r['pos_rmse'] > 0.5 for r in h10 if r['run'] == run and r['est'] == e)
check('intensity 4500 at fog 0.02 divergent B1 (claim 12)', d('env_f020_i4500', 'B1'), exact=12, fmt='{}'); check('intensity 500 divergence max over fog <= 0.12 (claim usable <= 3)', max(d(r, e) for r in ('env_f010_i0500', 'env_f020_i0500', 'env_f040_i0500', 'env_f080_i0500', 'env_f120_i0500') for e in ('B1', 'B2')), hi=3, fmt='{}')

# --- H11 claims
h11 = json.load(open(EXP / 'results_h11' / 'h11_grid_T4.json'))
FAIL7 = ['env_f020_i4500', 'env_f040_i4500', 'env_f080_i1500', 'env_f080_i4500', 'high_all4', 'env_f120_i4500', 'env_f0250_i1500']
def d11(run, est, rule): return sum(r['pos_rmse'] > 0.5 for r in h11 if r['run'] == run and r['est'] == est and r['rule'] == rule)
check('H11 divergent runs R1 over 7 cells (claim 208)', sum(d11(r, e, 'R1') for r in FAIL7 for e in ('B1', 'B2')), exact=208, fmt='{}')
check('H11 divergent runs R3b over 7 cells (claim 63)', sum(d11(r, e, 'R3b') for r in FAIL7 for e in ('B1', 'B2')), exact=63, fmt='{}')
check('H11 runs in 7 cells x 2 estimators x 30 seeds (claim 420)', 7 * 2 * 30, exact=420, fmt='{}')
b0_11 = float(np.median([r['pos_rmse'] for r in h11 if r['est'] == 'B0']))
def usable11(run, rule): return all(float(np.median([r['pos_rmse'] for r in h11 if r['run'] == run and r['est'] == e and r['rule'] == rule])) <= 0.25 * b0_11 and d11(run, e, rule) <= 3 for e in ('B1', 'B2'))
check('H11 usable cells with R3b (claim two of seven)', sum(usable11(r, 'R3b') for r in FAIL7), exact=2, fmt='{}')
check('H11 dense-fog cell made worse: env_f0500_i1500 R3b B1 > R1 B1 (claim 11 -> 16)', d11('env_f0500_i1500', 'B1', 'R3b') - d11('env_f0500_i1500', 'B1', 'R1'), lo=1, fmt='{}')

# --- H12 claims
h12 = {t_: json.load(open(EXP / 'results_h12' / f'h12_{t_}.json')) for t_ in ('T1', 'T4')}
def m12(t_, run, est, filt, key):
    return float(np.median([r[key] for r in h12[t_] if r['run'] == run and r['est'] == est and r['filt'] == filt and r['factor'] == 'none']))
worst = {f: max(m12(t_, run, e, f, k) / m12(t_, run, e, 'F0', k) for t_ in ('T1', 'T4') for run in ('medium_repeat2', 'medium_pair_narrow') for e in ('B1', 'B2') for k in ('pos_rmse', 'att_rmse')) for f in ('F1', 'F2', 'F3')}
check('H12 F1 largest nominal ratio (claim up to 14 percent)', (worst['F1'] - 1) * 100, lo=13.5, hi=14.5)
check('H12 F2 largest nominal ratio (claim factor of 3)', worst['F2'], lo=3.0, hi=3.3)
check('H12 F3 largest nominal ratio (claim factor of 7)', worst['F3'], lo=7.0, hi=7.6)
rr = [r for t_ in ('T1', 'T4') for r in h12[t_] if r['filt'] == 'F2' and r['factor'] == 'src_pos' and abs(r['level'] - 0.01) < 1e-12 and r['est'] == 'B2' and r['run'] == 'medium_pair_narrow']
check('H12 F2 map position error initial mm (claim 17)', float(np.median([r['map_pos_init'] for r in rr])) * 1000, lo=16.5, hi=17.0)
check('H12 F2 map position error final mm (claim remains 17)', float(np.median([r['map_pos_final'] for r in rr])) * 1000, lo=17.0, hi=18.0)
# --- H13 claims (center offset and beam detector)
h13 = json.load(open(EXP / 'results_h13' / 'h13_T1.json'))
def m13(est, method, dname, mag, key, run='medium_pair_narrow'):
    return float(np.median([r[key] for r in h13 if r['run'] == run and r['est'] == est and r['method'] == method and r['dir'] == dname and abs(r['mag'] - mag) < 1e-9]))
a1 = {d_: m13('B1', 'M0', d_, 5.0, 'att_rmse') for d_ in ('u', 'v')}
a2 = {d_: m13('B2', 'M0', d_, 5.0, 'att_rmse') for d_ in ('u', 'v')}
check('H13 5 px u: attitude with beam (claim 2.32)', a2['u'], lo=2.315, hi=2.325); check('H13 5 px u: points only (claim 1.26)', a1['u'], lo=1.25, hi=1.265)
check('H13 5 px v: attitude with beam (claim 1.86)', a2['v'], lo=1.855, hi=1.87); check('H13 5 px v: points only (claim 1.32)', a1['v'], lo=1.31, hi=1.325)
check('H13 1 px: min B2/B1 attitude ratio over directions (claim 0.60)', min(m13('B2', 'M0', d_, 1.0, 'att_rmse') / m13('B1', 'M0', d_, 1.0, 'att_rmse') for d_ in ('u', 'v')), lo=0.595, hi=0.605)
check('H13 1 px: max B2/B1 attitude ratio over directions (claim 0.75)', max(m13('B2', 'M0', d_, 1.0, 'att_rmse') / m13('B1', 'M0', d_, 1.0, 'att_rmse') for d_ in ('u', 'v')), lo=0.745, hi=0.76)
check('H13 nominal B2/B1 attitude ratio, current method (claim 0.40)', m13('B2', 'M0', 'none', 0.0, 'att_rmse') / m13('B1', 'M0', 'none', 0.0, 'att_rmse'), lo=0.395, hi=0.405)
check('H13 nominal B2 attitude: line fit (claim 0.395)', m13('B2', 'M1', 'none', 0.0, 'att_rmse'), lo=0.3945, hi=0.3955); check('H13 nominal B2 attitude: current (claim 0.334)', m13('B2', 'M0', 'none', 0.0, 'att_rmse'), lo=0.3335, hi=0.3345)
# beam usage diagnostic text (results_posthoc/beam_usage.txt), section medium_repeat2
import re as _re
_bu = (EXP / 'results_posthoc' / 'beam_usage.txt').read_text(encoding='utf-8').split('== ')
_sec = [x for x in _bu if x.startswith('medium_repeat2')][0]
_med = {(m_.group(1), m_.group(2)): float(m_.group(3)) for m_ in _re.finditer(r'(T\d) (src_0\d): .*?median ([0-9.]+) deg', _sec)}
_len = {(m_.group(1), m_.group(2)): int(m_.group(3)) for m_ in _re.finditer(r'(T\d) (src_0\d): .*?projected length >= 15 px \d+ \((\d+) %\)', _sec)}
check('src_04 median beam angle error T2-T4 min (claim 76)', min(_med[(t_, 'src_04')] for t_ in ('T2', 'T3', 'T4')), lo=75.5, hi=76.5)
check('src_04 median beam angle error T2-T4 max (claim 97)', max(_med[(t_, 'src_04')] for t_ in ('T2', 'T3', 'T4')), lo=96.5, hi=97.5)
check('src_03 usable-length share max over trajectories (claim too foreshortened, <= 25 percent)', max(_len[(t_, 'src_03')] for t_ in ('T1', 'T2', 'T3', 'T4')), hi=25, fmt='{}')
check('src_01 and src_02 median beam angle error max (claim well detected, < 1.2 deg)', max(_med[(t_, s_)] for t_ in ('T1', 'T2', 'T3', 'T4') for s_ in ('src_01', 'src_02')), hi=1.2)
two_lower = sum(m(t_, 'R1', pr_, 'B2', 'att_rmse') < m(t_, 'R1', 'medium_repeat2', 'B2', 'att_rmse') for t_ in ('T1', 'T2', 'T3', 'T4') for pr_ in ('medium_pair_wide', 'medium_pair_narrow'))
check('two-source B2 attitude below four-source in cells (claim 6 of 8)', two_lower, exact=6, fmt='{}')
# high fog on T4 (H11 grid, beam brightness 1500, rule R1): divergent seeds for fog density >= 0.08
_hf = [sum(r['pos_rmse'] > 0.5 for r in h11 if r['run'] == run_ and r['est'] == e_ and r['rule'] == 'R1') for run_ in ('env_f080_i1500', 'high_all4', 'env_f0250_i1500', 'env_f0500_i1500', 'env_f1000_i1500') for e_ in ('B1', 'B2')]
check('T4 fog density >= 0.08 divergent seeds, min over cells and estimators (claim failed, >= 8 of 30)', min(_hf), lo=8, fmt='{}')
check('T4 fog density >= 0.08 divergent seeds, max (<= 20 of 30)', max(_hf), hi=20, fmt='{}')
# high-fog diagnosis and sigma_px check (post hoc, results_posthoc)
import re as _re2
_sg = json.load(open(EXP / 'results_posthoc' / 'sigma_highfog.json'))
_cells = [(t_, e_) for t_ in ('T1', 'T2', 'T3', 'T4') for e_ in ('B1', 'B2')]
_d = lambda sig_, t_, e_, run_='high_all4': sum(r['pos_rmse'] > 0.5 for r in _sg if r['traj'] == t_ and r['est'] == e_ and r['run'] == run_ and r['sig'] == sig_)
check('sigma 3 px: divergent seeds in high fog, max over 8 cells (claim 0 of 30)', max(_d(3.0, t_, e_) for t_, e_ in _cells), exact=0, fmt='{}')
check('sigma 1 px: divergent seeds in high fog, max over 8 cells (claim up to 21 of 30)', max(_d(1.0, t_, e_) for t_, e_ in _cells), exact=21, fmt='{}')
_hd = (EXP / 'results_posthoc' / 'highfog_diag.md').read_text(encoding='utf-8')
_dv = [[float(x) for x in m_.groups()] for m_ in _re2.finditer(r'\| divergent \| \d+ \| [0-9.]+ \| ([0-9.]+) \| ([0-9.]+) \|', _hd)]
_nd = [[float(x) for x in m_.groups()] for m_ in _re2.finditer(r'\| not divergent \| \d+ \| [0-9.]+ \| ([0-9.]+) \| ([0-9.]+) \|', _hd)]
check('wrong-associated updates in frames 0-19, divergent runs median (claim about 50)', min(x[0] for x in _dv), lo=49, hi=51)
check('wrong-associated updates in frames 0-19, non-divergent runs (claim none)', max(x[0] for x in _nd), exact=0.0, fmt='{}')
check('attitude error at frame 20 in divergent runs, min (claim 2.4)', min(x[1] for x in _dv), lo=2.35, hi=2.45)
check('attitude error at frame 20 in divergent runs, max (claim 2.7)', max(x[1] for x in _dv), lo=2.65, hi=2.75)
_mp = [float(np.median([r['pos_rmse'] for r in _sg if r['traj'] == t_ and r['est'] == e_ and r['run'] == 'medium_repeat2' and r['sig'] == 3.0])) for t_, e_ in _cells]
check('medium fog position at sigma 3 px, min over 8 cells (claim 0.008)', min(_mp), lo=0.0075, hi=0.0085)
check('medium fog position at sigma 3 px, max over 8 cells (claim 0.025)', max(_mp), lo=0.0245, hi=0.0255)
_m = _re2.search(r'\| high_all4 \| [0-9]+ % \| ([0-9.]+) \|', _hd)
check('detected center offset in high fog, median pixels (claim 2.3)', float(_m.group(1)), lo=2.25, hi=2.35)
# H15 (pre-registered, seeds 900-929)
h15 = json.load(open(EXP / 'results_h15' / 'h15.json'))
def d15(t_, run_, e_, sg_):
    return sum(r['pos_rmse'] > 0.5 for r in h15 if r['traj'] == t_ and r['run'] == run_ and r['est'] == e_ and abs(r['sig'] - sg_) < 1e-9)
def m15(t_, run_, e_, sg_, k_):
    return float(np.median([r[k_] for r in h15 if r['traj'] == t_ and r['run'] == run_ and r['est'] == e_ and abs(r['sig'] - sg_) < 1e-9]))
_c15 = [(t_, e_) for t_ in ('T1', 'T2', 'T3', 'T4') for e_ in ('B1', 'B2')]
check('H15 sigma 3 px divergent in high fog, max over 8 cells (claim no more than 1)', max(d15(t_, 'high_all4', e_, 3.0) for t_, e_ in _c15), exact=1, fmt='{}')
_d1 = [d15(t_, 'high_all4', e_, 1.0) for t_, e_ in _c15 if d15(t_, 'high_all4', e_, 1.0) > 3]
check('H15 sigma 1 px cells with divergence (claim six)', len(_d1), exact=6, fmt='{}')
check('H15 sigma 1 px divergent in those cells, min (claim 7)', min(_d1), exact=7, fmt='{}')
check('H15 sigma 1 px divergent in those cells, max (claim 18)', max(_d1), exact=18, fmt='{}')
_lm15 = [(t_, run_, e_) for t_ in ('T1', 'T2', 'T3', 'T4') for run_ in ('low_all4', 'medium_repeat2') for e_ in ('B1', 'B2')]
_ra = [m15(t_, run_, e_, 3.0, 'att_rmse') / m15(t_, run_, e_, 1.0, 'att_rmse') for t_, run_, e_ in _lm15]
check('H15 attitude ratio sigma 3 / sigma 1 in low and medium fog, max (claim 1.9)', max(_ra), lo=1.85, hi=1.95)
check('H15 cells within 1.1 times (claim 13 of 16)', sum(r_ <= 1.1 for r_ in _ra), exact=13, fmt='{}')
# --- measured IMU noise with matched Q (H15R), larger and faster trajectories (H17), layout L2 (H18); updated 2026-10-13
_h15r = json.load(open(EXP / 'results_h15r' / 'h15r.json'))
_h17 = json.load(open(EXP / 'results_h17' / 'h17.json'))
_h18 = json.load(open(EXP / 'results_h18' / 'h18.json'))


def mA(t_, run_, e_, key, q_='matched', rule_='R1'):
    return float(np.median([r[key] for r in _h15r if r['part'] == 'A' and r['traj'] == t_ and r['run'] == run_ and r['est'] == e_ and r['qmode'] == q_ and r['rule'] == rule_]))


_b0m = [mA(t_, 'medium_repeat2', 'B0', 'pos_rmse') for t_ in TR]
check('H15R matched Q: inertial-only position median min (claim 1.9)', min(_b0m), lo=1.85, hi=1.95)
check('H15R matched Q: inertial-only position median max (claim 2.0)', max(_b0m), lo=1.95, hi=2.05)
_b1m = [mA(t_, r_, 'B1', 'pos_rmse') for t_ in TR for r_ in ('clear_all4', 'low_all4', 'medium_repeat2')]
check('H15R matched Q: points-only position median min (claim 0.002)', min(_b1m), lo=0.0015, hi=0.0025)
check('H15R matched Q: points-only position median max (claim 0.023)', max(_b1m), lo=0.0225, hi=0.0235)
_rm = [mA(t_, r_, 'B1', 'pos_rmse') / mA(t_, 'medium_repeat2', 'B0', 'pos_rmse') for t_ in TR for r_ in ('clear_all4', 'low_all4', 'medium_repeat2')]
check('H15R matched Q: points-only as percent of inertial-only, min (claim 0.1)', 100 * min(_rm), lo=0.05, hi=0.15)
check('H15R matched Q: points-only as percent of inertial-only, max (claim 1.2)', 100 * max(_rm), lo=1.15, hi=1.25)
_gm = [mA(t_, r_, 'B2', 'att_rmse') / mA(t_, r_, 'B1', 'att_rmse') for t_ in TR for r_ in ('medium_pair_wide', 'medium_pair_narrow')]
check('H15R matched Q: beam gain factor min (claim 1.9)', 1 / max(_gm), lo=1.85, hi=1.95)
check('H15R matched Q: beam gain factor max (claim 6.6)', 1 / min(_gm), lo=6.55, hi=6.65)


def m17(t_, run_, e_, key):
    return float(np.median([r[key] for r in _h17 if r['traj'] == t_ and r['run'] == run_ and r['est'] == e_ and r['rule'] == 'R1']))


_g17 = [m17(t_, r_, 'B1', 'att_rmse') / m17(t_, r_, 'B2', 'att_rmse') for t_ in ('T5', 'T6') for r_ in ('medium_pair_wide', 'medium_pair_narrow')]
check('H17 beam gain factor min (claim 1.8)', min(_g17), lo=1.75, hi=1.85)
check('H17 beam gain factor max (claim 6.0)', max(_g17), lo=5.95, hi=6.05)
import math as _m, sys as _s
_s.path.insert(0, 'C:/2_sim_for_Tyndall/scripts')
import traj_lib as _TL
_w = max(np.linalg.norm(np.gradient(np.array([_TL.pose('T6', t_)[3:] for t_ in np.arange(0, 20.001, 0.01)]), 0.01, axis=0), axis=1))
check('T6 peak angular rate in deg/s (claim 15)', _m.degrees(_w), lo=14.5, hi=15.5)


def m18(t_, run_, e_, key):
    return float(np.median([r[key] for r in _h18 if r['traj'] == t_ and r['run'] == run_ and r['est'] == e_]))


_a18 = [m18(t_, 'L2_medium_all4', 'B1', 'att_rmse') for t_ in TR]
check('H18 L2 four sources, points-only attitude median min (claim 0.13)', min(_a18), lo=0.125, hi=0.135)
check('H18 L2 four sources, points-only attitude median max (claim 0.31)', max(_a18), lo=0.305, hi=0.315)
_f18 = [m18(t_, 'L2_medium_all4', 'B1', 'att_rmse') / m18(t_, 'L2_medium_all4', 'B2', 'att_rmse') for t_ in TR]
check('H18 L2 four sources, beam gain factor min (claim 0.9)', min(_f18), lo=0.85, hi=0.95)
check('H18 L2 four sources, beam gain factor max (claim 1.0)', max(_f18), lo=0.95, hi=1.05)
_fb = [m18(t_, 'L2_medium_pair_b', 'B1', 'att_rmse') / m18(t_, 'L2_medium_pair_b', 'B2', 'att_rmse') for t_ in TR]
check('H18 L2 far pair (pair_b) beam gain factor min (claim 1.6)', min(_fb), lo=1.55, hi=1.65)
check('H18 L2 far pair (pair_b) beam gain factor max (claim 3.6)', max(_fb), lo=3.55, hi=3.65)
_fa = [m18(t_, 'L2_medium_pair_a', 'B1', 'att_rmse') / m18(t_, 'L2_medium_pair_a', 'B2', 'att_rmse') for t_ in TR]
check('H18 L2 near pair (pair_a) beam gain factor min (claim 0.8)', min(_fa), lo=0.75, hi=0.85)
check('H18 L2 near pair (pair_a) beam gain factor max (claim 1.3)', max(_fa), lo=1.25, hi=1.35)
check('conclusion: beam gain factor 1.9 (H15R matched Q) to 10 (H8 original noise) across noise models', min(1 / max(_gm), 1e9), lo=1.85, hi=1.95)
_g8 = [m(t_, 'R1', r_, 'B1', 'att_rmse') / m(t_, 'R1', r_, 'B2', 'att_rmse') for t_ in TR for r_ in ('medium_pair_wide', 'medium_pair_narrow')]
check('conclusion: original-model beam gain factor max (claim 10)', max(_g8), lo=9.5, hi=10.5)
# print
w = max(len(r[0]) for r in res)
for n, v, s in res:
    print(f'{s:4s} | {n:{w}s} | {v}')
print(f'\n{sum(r[2] == "PASS" for r in res)} PASS, {sum(r[2] == "FAIL" for r in res)} FAIL of {len(res)}')
