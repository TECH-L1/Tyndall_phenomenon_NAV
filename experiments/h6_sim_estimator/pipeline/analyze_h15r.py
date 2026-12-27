"""Aggregate H15R exactly as protocol_h15r.md defines. Reads results_h15r/h15r.json, writes h15r_summary.md."""
import json, pathlib
import numpy as np

RES = pathlib.Path(__file__).parents[1] / 'results_h15r'
rows = json.load(open(RES / 'h15r.json'))
TR = ['T1', 'T2', 'T3', 'T4']
out = []
P = out.append


def sel(part, t, run, e, sg, q, rule):
    return [r for r in rows if r['part'] == part and r['traj'] == t and r['run'] == run and r['est'] == e and abs(r['sig'] - sg) < 1e-9 and r['qmode'] == q and r['rule'] == rule]


def med(k, *a):
    return float(np.median([r[k] for r in sel(*a)]))


def nd(*a):
    return int(sum(r['pos_rmse'] > 0.5 for r in sel(*a)))


# ---------------- Part A
A = lambda t, run, e, q, rule='R1': ('A', t, run, e, 1.0, q, rule)
P('# H15R part A: measured noise, old Q vs matched Q (seeds 200-229, R1, sigma_px 1 px)\n')
P('## HR-0 premise: inertial-only position median >= 1.5 m on all 4 trajectories with the old Q')
b0o = [med('pos_rmse', *A(t, 'medium_repeat2', 'B0', 'old')) for t in TR]
P(f'- B0 old Q: {[round(x, 3) for x in b0o]} -> {"REPLICATED" if min(b0o) >= 1.5 else "NOT replicated"}')
P('\n## inertial-only (B0) old Q vs matched Q: position [m] / attitude [deg]')
for t in TR:
    P(f'- {t}: old {med("pos_rmse", *A(t, "medium_repeat2", "B0", "old")):.3f} / {med("att_rmse", *A(t, "medium_repeat2", "B0", "old")):.3f}; matched {med("pos_rmse", *A(t, "medium_repeat2", "B0", "matched")):.3f} / {med("att_rmse", *A(t, "medium_repeat2", "B0", "matched")):.3f}')
P('\n## HR-1 position bound with matched Q: B1/B0 position ratio <= 0.25 in at least 11 of 12 cells (clear, low, medium_repeat2 x 4 trajectories)')
n1 = 0
for t in TR:
    for run in ('clear_all4', 'low_all4', 'medium_repeat2'):
        b0 = med('pos_rmse', *A(t, 'medium_repeat2', 'B0', 'matched')); b1 = med('pos_rmse', *A(t, run, 'B1', 'matched')); ok = b1 <= 0.25 * b0; n1 += ok
        P(f'- {t} {run}: B0 {b0:.3f}, B1 {b1:.4f}, ratio {b1 / b0:.4f} -> {"PASS" if ok else "FAIL"}')
P(f'- cells passed {n1}/12 -> {"SUPPORTED" if n1 >= 11 else "NOT SUPPORTED"}')
P('\n## HR-2 beam gain with matched Q (medium_pair_wide, medium_pair_narrow x 4 trajectories): (a) att B2/B1 <= 0.5 in >= 4 of 8; (b) pos B2/B1 <= 1.5 in >= 7 of 8')
na = nb = 0
for t in TR:
    for run in ('medium_pair_wide', 'medium_pair_narrow'):
        a1, a2 = med('att_rmse', *A(t, run, 'B1', 'matched')), med('att_rmse', *A(t, run, 'B2', 'matched'))
        p1, p2 = med('pos_rmse', *A(t, run, 'B1', 'matched')), med('pos_rmse', *A(t, run, 'B2', 'matched'))
        na += a2 <= 0.5 * a1; nb += p2 <= 1.5 * p1
        P(f'- {t} {run}: att B1 {a1:.3f} B2 {a2:.3f} (ratio {a2 / a1:.3f}); pos B1 {p1:.4f} B2 {p2:.4f} (ratio {p2 / p1:.3f})')
P(f'- (a) {na}/8 -> {"SUPPORTED" if na >= 4 else "NOT SUPPORTED"}; (b) {nb}/8 -> {"SUPPORTED" if nb >= 7 else "NOT SUPPORTED"}')
P('\n## HR-3 association rule with matched Q: R1 divergent <= 2/30 in at least 30 of 32 medium cells; R0 divergent total >= 16')
M = A_MED = ['medium_repeat2', 'medium_pair_wide', 'medium_pair_narrow', 'medium_missing3']
cells = [(t, run, e, nd(*A(t, run, e, 'matched', 'R1'))) for t in TR for run in M for e in ('B1', 'B2')]
r0 = sum(nd(*A(t, run, e, 'matched', 'R0')) for t in TR for run in M for e in ('B1', 'B2'))
nok = sum(c[3] <= 2 for c in cells)
P(f'- R1 cells with <= 2/30: {nok}/32 (max {max(c[3] for c in cells)}) -> {"SUPPORTED" if nok >= 30 else "NOT SUPPORTED"}; R0 divergent total {r0} -> {"problem replicates" if r0 >= 16 else "NOT replicated"}')
P('\n## HR-4 matched Q does not degrade: matched/old median ratio <= 1.1 in at least 10 of 12 cells (B1 in clear, low, medium_repeat2 x 4 trajectories), for position and for attitude')
rp = []; ra = []
for t in TR:
    for run in ('clear_all4', 'low_all4', 'medium_repeat2'):
        rp.append(med('pos_rmse', *A(t, run, 'B1', 'matched')) / med('pos_rmse', *A(t, run, 'B1', 'old')))
        ra.append(med('att_rmse', *A(t, run, 'B1', 'matched')) / med('att_rmse', *A(t, run, 'B1', 'old')))
P(f'- position: {sum(x <= 1.1 for x in rp)}/12 (ratio {min(rp):.2f}-{max(rp):.2f}); attitude: {sum(x <= 1.1 for x in ra)}/12 (ratio {min(ra):.2f}-{max(ra):.2f}) -> {"SUPPORTED" if sum(x <= 1.1 for x in rp) >= 10 and sum(x <= 1.1 for x in ra) >= 10 else "NOT SUPPORTED"}')
P('\n## descriptive: medians matched Q [pos m / att deg]')
for t in TR:
    for run, e in (('clear_all4', 'B1'), ('low_all4', 'B1'), ('medium_repeat2', 'B1'), ('medium_repeat2', 'B2'), ('medium_pair_narrow', 'B1'), ('medium_pair_narrow', 'B2')):
        P(f'- {t} {run} {e}: old {med("pos_rmse", *A(t, run, e, "old")):.4f} / {med("att_rmse", *A(t, run, e, "old")):.3f}; matched {med("pos_rmse", *A(t, run, e, "matched")):.4f} / {med("att_rmse", *A(t, run, e, "matched")):.3f}')

# ---------------- Part B
B = lambda t, run, e, sg: ('B', t, run, e, sg, 'matched', 'R1')
P('\n\n# H15R part B: sigma_px sweep under measured noise with matched Q (seeds 900-929)\n')
cb = [(t, e) for t in TR for e in ('B1', 'B2')]
n0 = sum(nd(*B(t, 'high_all4', e, 1.0)) > 3 for t, e in cb)
P(f'## HRB-0 premise: sigma 1 px high-fog cells with > 3/30 divergent: {n0}/8 -> {"REPLICATED" if n0 >= 6 else "NOT replicated"} (needs >= 6)')
P('\n## divergent seeds in high fog (sigma 1 / 2 / 3 px)')
P('| trajectory | B1 | B2 |'); P('|---|---|---|')
for t in TR:
    P(f'| {t} | ' + ' | '.join(' / '.join(str(nd(*B(t, "high_all4", e, sg))) for sg in (1.0, 2.0, 3.0)) for e in ('B1', 'B2')) + ' |')
h1 = all(nd(*B(t, 'high_all4', e, 3.0)) <= 3 for t, e in cb)
P(f'\n## HRB-1 sigma 3 px, high-fog divergent <= 3/30 in all 8 cells: max {max(nd(*B(t, "high_all4", e, 3.0)) for t, e in cb)} -> {"SUPPORTED" if h1 else "NOT SUPPORTED"}')
lm = [(t, run, e) for t in TR for run in ('low_all4', 'medium_repeat2') for e in ('B1', 'B2')]
rpos = [med('pos_rmse', *B(t, run, e, 3.0)) / med('pos_rmse', *B(t, run, e, 1.0)) for t, run, e in lm]
oka = sum(r_ <= 1.5 and nd(*B(t, run, e, 3.0)) <= 3 for r_, (t, run, e) in zip(rpos, lm))
P(f'\n## HRB-2a low/medium 16 cells: position sigma3/sigma1 <= 1.5 and divergent <= 3/30: {oka}/16 (position ratio {min(rpos):.2f}-{max(rpos):.2f}) -> {"SUPPORTED" if oka == 16 else "NOT SUPPORTED"}')
ratt = [med('att_rmse', *B(t, run, e, 3.0)) / med('att_rmse', *B(t, run, e, 1.0)) for t, run, e in lm]
okb = sum(r_ <= 1.1 for r_ in ratt)
P(f'## HRB-2b attitude sigma3/sigma1 <= 1.1 in >= 14 of 16 cells: {okb}/16 (ratio {min(ratt):.2f}-{max(ratt):.2f}) -> {"SUPPORTED" if okb >= 14 else "NOT SUPPORTED"}')
P(f'   cells above 1.1: {[(t, run, e, round(r_, 2)) for r_, (t, run, e) in zip(ratt, lm) if r_ > 1.1]}')
P(f'## HRB-3 fog-matched setting F meets HRB-1 (by construction for low/medium): {"SUPPORTED" if h1 else "NOT SUPPORTED"}')
g1 = [med('att_rmse', *B(t, 'medium_pair_narrow', 'B2', 1.0)) / med('att_rmse', *B(t, 'medium_pair_narrow', 'B1', 1.0)) for t in TR]
g3 = [med('att_rmse', *B(t, 'medium_pair_narrow', 'B2', 3.0)) / med('att_rmse', *B(t, 'medium_pair_narrow', 'B1', 3.0)) for t in TR]
P(f'## HRB-4 medium_pair_narrow B2/B1 attitude ratio <= 0.5 under sigma 3 px in >= 3 of 4 trajectories: sigma1 {[round(x, 2) for x in g1]}; sigma3 {[round(x, 2) for x in g3]} -> {"SUPPORTED" if sum(x <= 0.5 for x in g3) >= 3 else "NOT SUPPORTED"}')
P('\n## sigma 2 px (descriptive)')
P(f'- max divergent in high fog at 2 px: {max(nd(*B(t, "high_all4", e, 2.0)) for t, e in cb)}/30')
P('\n## medians (position m / attitude deg), sigma 1 px and sigma 3 px, matched Q')
P('| trajectory | run | est | sigma 1 | sigma 3 |'); P('|---|---|---|---|---|')
for t in TR:
    for run in ('low_all4', 'medium_repeat2', 'medium_pair_narrow', 'high_all4'):
        for e in ('B1', 'B2'):
            P(f'| {t} | {run} | {e} | {med("pos_rmse", *B(t, run, e, 1.0)):.3f} / {med("att_rmse", *B(t, run, e, 1.0)):.3f} | {med("pos_rmse", *B(t, run, e, 3.0)):.3f} / {med("att_rmse", *B(t, run, e, 3.0)):.3f} |')
text = '\n'.join(out)
(RES / 'h15r_summary.md').write_text(text, encoding='utf-8')
print(text)
