"""Aggregate H18 exactly as protocol_h18.md defines. Reads results_h18/h18.json (+ detections for the beam-usage count), writes h18_summary.md."""
import json, math, pathlib, sys, types
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h6b as R
import simdata as S
import traj_ctx as C
import layout_ctx as LC
import eskf as E

RES = pathlib.Path(__file__).parents[1] / 'results_h18'
rows = json.load(open(RES / 'h18.json'))
TR = ['T1', 'T2', 'T3', 'T4']
out = []
P = out.append


def sel(t, run, e):
    return [r for r in rows if r['traj'] == t and r['run'] == run and r['est'] == e]


def med(k, *a):
    return float(np.median([r[k] for r in sel(*a)]))


def nd(*a):
    return int(sum(r['pos_rmse'] > 0.5 for r in sel(*a)))


P('# H18: layout L2 (seeds 1300-1329, measured IMU noise, matched Q, R1, sigma_px 1 px)\n')
# ---- H18-0 beam usage (L2_medium_all4; frames where the source is visible and a core is within 5 px of the oracle projection; oracle used for evaluation only)
LC.set_layout()
P('## H18-0 usable beams per trajectory (L2_medium_all4): a source counts as usable if >= 90 % of detected cores have a model segment >= 15 px, >= 80 % deliver a shaft direction, and the median angle error vs the model at the true pose is <= 5 deg')
usable = {}
for t in TR:
    LC.set_traj(t)
    det = R.detections('L2_medium_all4'); orc = R.oracle(); tt, gp, gq, gv = S.ground_truth()
    cnt = 0
    for si, s in enumerate(R.SRC):
        nb = nl = ns = 0
        errs = []
        for cam in ('left', 'right'):
            for i in range(S.N_FRAMES):
                o = orc.get((i, cam, si))
                if o is None:
                    continue
                best = None
                for b in det[cam][i]:
                    d = math.hypot(b['u'] - o[0], b['v'] - o[1])
                    if d <= 5.0 and (best is None or d < best[0]):
                        best = (d, b)
                if best is None:
                    continue
                nb += 1
                b = best[1]
                th_m, Hl, length = E.line_angle(types.SimpleNamespace(p=gp[i], q=gq[i]), s['p'], s['d'], S.K, S.BASELINE, S.R_OC_B, cam)
                nl += length >= R.MIN_LINE_PX
                if b['shaft'] is not None:
                    ns += 1
                    errs.append(abs(math.degrees(E.wrap(b['shaft']['theta'] - th_m))))
        ok = nb > 0 and nl / nb >= 0.9 and ns / nb >= 0.8 and bool(errs) and float(np.median(errs)) <= 5.0
        cnt += bool(ok)
        em = float(np.median(errs)) if errs else float('nan')
        P(f'- {t} {s["id"]}: cores {nb}, length>=15px {100 * nl / max(nb, 1):.0f} %, shaft {100 * ns / max(nb, 1):.0f} %, angle error median {em:.1f} deg -> {"usable" if ok else "not usable"}')
    usable[t] = cnt
    P(f'  => usable beams on {t}: {cnt}')
n0 = sum(v >= 3 for v in usable.values())
P(f'- H18-0: >= 3 usable beams on {n0}/4 trajectories (needs >= 3) -> {"SUPPORTED" if n0 >= 3 else "NOT SUPPORTED"}')
# ---- H18-1
P('\n## H18-1 position bound: B1/B0 <= 0.25 in at least 11 of 12 cells (clear, low, medium_all4 x 4 trajectories)')
n1 = 0
for t in TR:
    b0 = med('pos_rmse', t, 'L2_medium_all4', 'B0')
    for run in ('L2_clear_all4', 'L2_low_all4', 'L2_medium_all4'):
        b1 = med('pos_rmse', t, run, 'B1'); ok = b1 <= 0.25 * b0; n1 += ok
        P(f'- {t} {run}: B0 {b0:.3f}, B1 {b1:.4f}, ratio {b1 / b0:.4f} -> {"PASS" if ok else "FAIL"}')
P(f'- cells passed {n1}/12 -> {"SUPPORTED" if n1 >= 11 else "NOT SUPPORTED"}')
# ---- H18-2
P('\n## H18-2 beam gain with 4 sources: att B2/B1 <= 0.5 (L2_medium_all4 x 4 trajectories), needs >= 3 of 4')
r4 = []
for t in TR:
    a1, a2 = med('att_rmse', t, 'L2_medium_all4', 'B1'), med('att_rmse', t, 'L2_medium_all4', 'B2')
    r4.append(a2 / a1)
    P(f'- {t}: att B1 {a1:.3f} B2 {a2:.3f} (ratio {a2 / a1:.3f}); pos B1 {med("pos_rmse", t, "L2_medium_all4", "B1"):.4f} B2 {med("pos_rmse", t, "L2_medium_all4", "B2"):.4f}')
P(f'- {sum(x <= 0.5 for x in r4)}/4 -> {"SUPPORTED" if sum(x <= 0.5 for x in r4) >= 3 else "NOT SUPPORTED"}')
# ---- H18-3
P('\n## H18-3 more beams do not hurt: median att ratio B2/B1 over L2_medium_all4 (4 cells) <= median over L2_medium_pair_a and L2_medium_pair_b (8 cells)')
r2 = [med('att_rmse', t, run, 'B2') / med('att_rmse', t, run, 'B1') for t in TR for run in ('L2_medium_pair_a', 'L2_medium_pair_b')]
r3 = [med('att_rmse', t, 'L2_medium_tri', 'B2') / med('att_rmse', t, 'L2_medium_tri', 'B1') for t in TR]
P(f'- 2 sources: {[round(x, 3) for x in r2]} (median {np.median(r2):.3f}); 3 sources: {[round(x, 3) for x in r3]} (median {np.median(r3):.3f}); 4 sources: {[round(x, 3) for x in r4]} (median {np.median(r4):.3f})')
P(f'- -> {"SUPPORTED" if np.median(r4) <= np.median(r2) else "NOT SUPPORTED"}')
# ---- H18-4
P('\n## H18-4 harm: R1 divergent <= 3/30 in at least 30 of 32 medium cells (all4, tri, pair_a, pair_b x 4 trajectories x B1, B2), and pos B2/B1 <= 1.5 in at least 14 of 16 B2/B1 pairs')
MR = ('L2_medium_all4', 'L2_medium_tri', 'L2_medium_pair_a', 'L2_medium_pair_b')
cells = [(t, run, e, nd(t, run, e)) for t in TR for run in MR for e in ('B1', 'B2')]
nok = sum(c[3] <= 3 for c in cells)
pp = [med('pos_rmse', t, run, 'B2') / med('pos_rmse', t, run, 'B1') for t in TR for run in MR]
P(f'- divergent <= 3/30 in {nok}/32 cells (max {max(c[3] for c in cells)}); position ratio <= 1.5 in {sum(x <= 1.5 for x in pp)}/16 (max {max(pp):.2f}) -> {"SUPPORTED" if nok >= 30 and sum(x <= 1.5 for x in pp) >= 14 else "NOT SUPPORTED"}')
P('\n## C0 control: accepted updates with sources off (L2_medium_off)')
c0 = sum(r['acc_pt'] + r['acc_ang'] for r in rows if r['run'] == 'L2_medium_off')
P(f'- total accepted updates {c0} -> {"PASS" if c0 == 0 else "FAIL"}')
P('\n## descriptive: medians [pos m / att deg] and divergent seeds')
P('| trajectory | run | B1 | B2 | divergent B1 / B2 |')
P('|---|---|---|---|---|')
for t in TR:
    for run in ('L2_clear_all4', 'L2_low_all4') + MR:
        P(f'| {t} | {run} | {med("pos_rmse", t, run, "B1"):.4f} / {med("att_rmse", t, run, "B1"):.3f} | {med("pos_rmse", t, run, "B2"):.4f} / {med("att_rmse", t, run, "B2"):.3f} | {nd(t, run, "B1")} / {nd(t, run, "B2")} |')
text = '\n'.join(out)
(RES / 'h18_summary.md').write_text(text, encoding='utf-8')
print(text)
