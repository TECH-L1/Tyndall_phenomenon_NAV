"""Aggregate H16 exactly as protocol_h16.md defines. Reads results_h16/h16.json, writes h16_summary.md."""
import json, pathlib
import numpy as np

RES = pathlib.Path(__file__).parents[1] / 'results_h16'
rows = json.load(open(RES / 'h16.json'))
TR = ['T1', 'T2', 'T3', 'T4']
SET = ['A', 'S1', 'S4', 'S14']
out = []
P = out.append


def sel(part, t, run, est, st, dname='none', mag=0.0, sig=1.0):
    return [r for r in rows if r['part'] == part and r['traj'] == t and r['run'] == run and r['est'] == est and r['setting'] == st
            and r['dir'] == dname and abs(r['mag'] - mag) < 1e-9 and abs(r['sig'] - sig) < 1e-9]


def med(k, *a, **kw):
    return float(np.median([r[k] for r in sel(*a, **kw)]))


def nd(*a, **kw):
    return int(sum(r['pos_rmse'] > 0.5 for r in sel(*a, **kw)))


# ---------------- part 1
P('# H16 (seeds 1100-1129, measured IMU noise, matched Q, R1, sigma_px 1 px)\n')
P('## Part 1: beam gain, medium_pair_wide and medium_pair_narrow x 4 trajectories (8 cells). ratio = median attitude RMSE of B2 / of B1\n')
cells = [(t, run) for t in TR for run in ('medium_pair_wide', 'medium_pair_narrow')]
ratio = {s: [] for s in SET}
posr = {s: [] for s in SET}
P('| trajectory | run | B1 att | ' + ' | '.join(f'B2-{s} ratio' for s in SET) + ' |')
P('|---|---|---|' + '---|' * len(SET))
for t, run in cells:
    b1a = med('att_rmse', 1, t, run, 'B1', 'A'); b1p = med('pos_rmse', 1, t, run, 'B1', 'A')
    row = []
    for s in SET:
        ratio[s].append(med('att_rmse', 1, t, run, 'B2', s) / b1a)
        posr[s].append(med('pos_rmse', 1, t, run, 'B2', s) / b1p)
        row.append(f'{ratio[s][-1]:.3f}')
    P(f'| {t} | {run} | {b1a:.3f} | ' + ' | '.join(row) + ' |')
nA = sum(r <= 0.5 for r in ratio['A'])
P(f'\n- H16-0 baseline A ratio <= 0.5 in {nA}/8 cells (needs >= 4) -> {"PREMISE REPLICATED" if nA >= 4 else "PREMISE NOT replicated"}')
for h, s in (('H16-1', 'S1'), ('H16-2', 'S4'), ('H16-3', 'S14')):
    better = sum(a < b for a, b in zip(ratio[s], ratio['A']))
    mr = float(np.median([a / b for a, b in zip(ratio[s], ratio['A'])]))
    P(f'- {h} {s}: ratio lower than A in {better}/8 cells (needs >= 6), median of ratio_{s}/ratio_A = {mr:.3f} (needs <= 0.90) -> {"SUPPORTED" if better >= 6 and mr <= 0.9 else "NOT SUPPORTED"}')
for s in SET:
    ok = sum(r <= 1.5 for r in posr[s])
    P(f'- H16-4 {s}: position ratio B2/B1 <= 1.5 in {ok}/8 cells (needs >= 7; max {max(posr[s]):.2f}) -> {"SUPPORTED" if ok >= 7 else "NOT SUPPORTED"}')

# ---------------- part 2
P('\n## Part 2: centre-offset robustness, T1 (offset applied to the detected centre, which feeds the point measurement and, for A and S4, the beam origin)\n')
VARS = [('none', 0.0), ('u', 1.0), ('u', 2.0), ('u', 5.0), ('v', 2.0), ('v', 5.0)]
for run in ('medium_pair_narrow', 'medium_repeat2'):
    P(f'### {run}: median attitude RMSE [deg]: B1, then B2 per setting; ratio B2/B1 in brackets')
    P('| offset | B1 | ' + ' | '.join(f'B2-{s}' for s in SET) + ' |'); P('|---|---|' + '---|' * len(SET))
    for dname, mag in VARS:
        b1 = med('att_rmse', 2, 'T1', run, 'B1', 'A', dname, mag)
        P(f'| {dname} {mag:g} px | {b1:.3f} | ' + ' | '.join(f'{med("att_rmse", 2, "T1", run, "B2", s, dname, mag):.3f} [{med("att_rmse", 2, "T1", run, "B2", s, dname, mag) / b1:.2f}]' for s in SET) + ' |')
    P('')
run = 'medium_pair_narrow'
def r2(s, dname, mag):
    return med('att_rmse', 2, 'T1', run, 'B2', s, dname, mag) / med('att_rmse', 2, 'T1', run, 'B1', 'A', dname, mag)
pre = [r2('A', 'u', 2.0), r2('A', 'v', 2.0)]
P(f'- premise (descriptive): A ratio at 2 px: horizontal {pre[0]:.2f}, vertical {pre[1]:.2f}')
h5 = r2('S1', 'u', 2.0) <= 0.5 and r2('S1', 'v', 2.0) <= 0.5
P(f'- H16-5 S1 ratio <= 0.5 at 2 px horizontal and vertical: {r2("S1", "u", 2.0):.2f}, {r2("S1", "v", 2.0):.2f} -> {"SUPPORTED" if h5 else "NOT SUPPORTED"}')
a0, s0 = med('att_rmse', 2, 'T1', run, 'B2', 'A', 'none', 0.0), med('att_rmse', 2, 'T1', run, 'B2', 'S1', 'none', 0.0)
P(f'- H16-6 S1 attitude at 0 px <= 1.1 x A: {s0:.3f} vs {a0:.3f} (ratio {s0 / a0:.2f}) -> {"SUPPORTED" if s0 <= 1.1 * a0 else "NOT SUPPORTED"}')
h7 = r2('S1', 'u', 5.0) <= 1.0 and r2('S1', 'v', 5.0) <= 1.0
P(f'- H16-7 S1 gain does not reverse at 5 px (B2/B1 <= 1.0 horizontal and vertical): {r2("S1", "u", 5.0):.2f}, {r2("S1", "v", 5.0):.2f} -> {"SUPPORTED" if h7 else "NOT SUPPORTED"}')

# ---------------- part 3
P('\n## Part 3: harm check, 4-source and 3-source medium fog (medium_repeat2, medium_missing3 x 4 trajectories = 8 cells), B2\n')
c3 = [(t, run) for t in TR for run in ('medium_repeat2', 'medium_missing3')]
for s in SET:
    div = [nd(3, t, run, 'B2', s) for t, run in c3]
    P(f'- {s}: divergent per cell {div} (max {max(div)})')
for h, s in (('H16-8', 'S1'), ('H16-9', 'S4'), ('H16-10', 'S14')):
    divok = sum(nd(3, t, run, 'B2', s) <= 3 for t, run in c3)
    ra = [med('att_rmse', 3, t, run, 'B2', s) / med('att_rmse', 3, t, run, 'B2', 'A') for t, run in c3]
    rp = [med('pos_rmse', 3, t, run, 'B2', s) / med('pos_rmse', 3, t, run, 'B2', 'A') for t, run in c3]
    okc = sum(a <= 1.1 and p <= 1.1 for a, p in zip(ra, rp))
    P(f'- {h} {s}: divergent <= 3/30 in {divok}/8 cells (needs >= 7); median att and pos ratio to A <= 1.1 in {okc}/8 cells (needs >= 7; att {min(ra):.2f}-{max(ra):.2f}, pos {min(rp):.2f}-{max(rp):.2f}) -> {"SUPPORTED" if divok >= 7 and okc >= 7 else "NOT SUPPORTED"}')
P('\n| trajectory | run | B1 att | ' + ' | '.join(f'B2-{s} att' for s in SET) + ' |'); P('|---|---|---|' + '---|' * len(SET))
for t, run in c3:
    P(f'| {t} | {run} | {med("att_rmse", 3, t, run, "B1", "A"):.3f} | ' + ' | '.join(f'{med("att_rmse", 3, t, run, "B2", s):.3f}' for s in SET) + ' |')

# ---------------- part 4
P('\n## Part 4 (descriptive): high fog, divergent seeds of 30 per trajectory T1/T2/T3/T4\n')
for sg in (1.0, 3.0):
    P(f'- sigma_px {sg:g} px, B1: {[nd(4, t, "high_all4", "B1", "A", sig=sg) for t in TR]}')
    for s in SET:
        P(f'- sigma_px {sg:g} px, B2-{s}: {[nd(4, t, "high_all4", "B2", s, sig=sg) for t in TR]}')
text = '\n'.join(out)
(RES / 'h16_summary.md').write_text(text, encoding='utf-8')
print(text)
