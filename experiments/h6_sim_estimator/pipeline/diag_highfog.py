"""Diagnostic (descriptive): why the lights-only estimators fail in high fog (density 0.12), trajectory T4.
Part A: detection level (oracle projection used for EVALUATION only), medium_repeat2 (0.04) against high_all4 (0.12).
Part B: estimator timeline for seeds 200-229, B1 (points) and B2 (points + beams), rule R1: when does the error start and what happens to the updates.
usage: python -I diag_highfog.py"""
import math, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h7 as H
import run_h6b as R
import simdata as S
import traj_ctx as C

traj = 'T4'
C.set_trajectory(traj)
out = []
P = out.append

# ---------------- Part A ----------------
P('## A. Detection level (T4)')
P('| run | core detected | median center offset px | p95 offset px | fragmented cores | wrong-peak cores | mean peak of true core |')
P('|---|---|---|---|---|---|---|')
for run in ['medium_repeat2', 'high_all4']:
    det = R.detections(run); orc = R.oracle()
    offs = []; n_vis = n_det = n_frag = n_wrong = 0; peaks = []
    for si in range(len(R.SRC)):
        for cam in ('left', 'right'):
            for i in range(S.N_FRAMES):
                o = orc.get((i, cam, si))
                if o is None:
                    continue
                n_vis += 1
                blobs = det[cam][i]
                cand = sorted(((math.hypot(b['u'] - o[0], b['v'] - o[1]), b) for b in blobs), key=lambda t: t[0])
                if not cand or cand[0][0] > 12:
                    continue
                n_det += 1
                d0, b0 = cand[0]
                offs.append(d0); peaks.append(b0['peak'])
                near = [b for d, b in cand[1:] if d <= 15 and b['peak'] >= 0.5 * b0['peak']]
                if near:
                    n_frag += 1
                strongest = max(blobs, key=lambda b: b['peak'])
                # strongest blob within 40 px of the source that is not the nearest-to-truth one
                loc = [b for b in blobs if math.hypot(b['u'] - o[0], b['v'] - o[1]) <= 40]
                if loc and max(loc, key=lambda b: b['peak']) is not b0:
                    n_wrong += 1
    P(f'| {run} | {100*n_det/n_vis:.0f} % | {np.median(offs):.2f} | {np.percentile(offs, 95):.2f} | {100*n_frag/n_det:.1f} % | {100*n_wrong/n_det:.1f} % | {np.mean(peaks):.0f} |')

# ---------------- Part B ----------------
P('\n## B. Estimator timeline (T4, high_all4, rule R1, seeds 200-229)')


def timeline(run, est, seed):
    t, gp, gq, gv = S.ground_truth()
    gyro, acc = S.noisy_imu(1000 + seed)
    rng_init = np.random.default_rng(2000 + seed); rng_det = np.random.default_rng(3000 + seed)
    st = H.make_filter(rng_init, gp[0], gq[0], 1.0)
    perr = np.zeros(S.N_FRAMES); aerr = np.zeros(S.N_FRAMES); acc_pt = np.zeros(S.N_FRAMES); mis = np.zeros(S.N_FRAMES)
    for i in range(S.N_FRAMES):
        if i > 0:
            for k in range(5 * (i - 1), 5 * i):
                st.propagate(gyro[k], acc[k], S.DT_IMU)
        if i <= R.ZUPT_END_FRAME:
            st.zupt(R.ZUPT_SIGMA)
        a, b, m = H.frame_update(st, run, i, est == 'B2', rng_det, 'R1')
        acc_pt[i] = a; mis[i] = m
        perr[i] = np.linalg.norm(st.p - gp[i]); aerr[i] = S.attitude_error_deg(st.q, gq[i])
    return perr, aerr, acc_pt, mis


for est in ('B1', 'B2'):
    div = []; ok = []
    for seed in range(200, 230):
        perr, aerr, acc_pt, mis = timeline('high_all4', est, seed)
        rm = float(np.sqrt(np.mean(perr[200:] ** 2)))
        rec = dict(seed=seed, rmse=rm, acc_early=acc_pt[:20].mean(), acc_late=acc_pt[200:].mean(), mis_early=mis[:20].sum(), mis_total=mis.sum(),
                   att_f20=aerr[19], att_f100=aerr[100], first_cross=int(np.argmax(perr > 0.5)) if (perr > 0.5).any() else -1,
                   acc_after=acc_pt[int(np.argmax(perr > 0.5)):].mean() if (perr > 0.5).any() else float('nan'))
        (div if rm > 0.5 else ok).append(rec)
    def agg(L, k):
        return f'{np.median([r[k] for r in L]):.2f}' if L else 'n/a'
    P(f'\n### {est}: divergent {len(div)} of 30')
    P('| group | n | accepted point updates per frame, frames 0-19 | wrong-associated updates in frames 0-19 | attitude error at frame 20 [deg] | attitude error at frame 100 [deg] | first frame with position error > 0.5 m | accepted per frame after that | accepted per frame, frames 200-399 |')
    P('|---|---|---|---|---|---|---|---|---|')
    for name, L in (('divergent', div), ('not divergent', ok)):
        P(f'| {name} | {len(L)} | {agg(L,"acc_early")} | {agg(L,"mis_early")} | {agg(L,"att_f20")} | {agg(L,"att_f100")} | {agg([r for r in L if r["first_cross"]>=0] and [dict(first_cross=r["first_cross"]) for r in L if r["first_cross"]>=0], "first_cross") if any(r["first_cross"]>=0 for r in L) else "n/a"} | {agg([r for r in L if r["first_cross"]>=0], "acc_after") if any(r["first_cross"]>=0 for r in L) else "n/a"} | {agg(L,"acc_late")} |')

text = '\n'.join(out)
pathlib.Path(__file__).parents[1].joinpath('results_posthoc', 'highfog_diag.md').write_text(text, encoding='utf-8')
print(text)
