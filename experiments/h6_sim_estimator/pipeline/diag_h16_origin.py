"""Descriptive diagnostic for H16 (not pre-registered): is the filter-predicted source pixel closer to the true pixel than the detected core centre?
Runs B2-A on medium_pair_narrow and medium_repeat2, T1-T4, seeds 1100-1109; after each frame compares, per active source and camera,
|predicted pixel - oracle| (state after the frame's updates) with |nearest detected centre within 8 px - oracle|. Oracle is evaluation only.
usage: python -I diag_h16_origin.py"""
import math, sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h16 as X
import run_h7 as H
import run_h6b as R
import eskf as E
import simdata as S
import traj_ctx as C
import run_imu_realnoise as N

orig = X.frame_update
STAT = []


def wrapped(st, run, i, use_beam, rng, rule):
    r = orig(st, run, i, use_beam, rng, rule)
    det = X.cache(run)
    for cam in ('left', 'right'):
        for si in R.CFG_RUNS[run]['active']:
            ou = R.oracle().get((i, cam, si))
            if ou is None:
                continue
            pr, _ = E.point_pixel(st, R.SRC[si]['p'], S.K, S.BASELINE, S.R_OC_B, cam)
            ep = math.hypot(pr[0] - ou[0], pr[1] - ou[1])
            near = [math.hypot(b['u'] - ou[0], b['v'] - ou[1]) for b in det[cam][i]]
            near = [d for d in near if d <= 8.0]
            if near:
                STAT.append((run, C._STATE['name'], ep, min(near), i))
    return r


H.frame_update = wrapped
for run in ('medium_pair_narrow', 'medium_repeat2'):
    STAT.clear()
    for t in ['T1', 'T2', 'T3', 'T4']:
        C.set_trajectory(t)
        S.noisy_imu = N.real_noisy_imu; R.Q_PARAMS = X.Q_REAL; R.SIG_PX = 1.0
        for seed in range(1100, 1110):
            X.CFG.update(origin='det', smooth=False, off=(0.0, 0.0), seed=seed); X.HIST.clear()
            H.run_one((run, 'B2', seed, 'R1', 1.0))
    a = np.array([[s[2], s[3]] for s in STAT if s[4] >= 200])  # evaluation window t >= 10 s
    print(run, 'n', len(a), '| predicted pixel error: median %.2f p90 %.2f px | detected centre error: median %.2f p90 %.2f px | predicted closer in %.0f %% of cases' % (np.median(a[:, 0]), np.percentile(a[:, 0], 90), np.median(a[:, 1]), np.percentile(a[:, 1], 90), 100 * np.mean(a[:, 0] < a[:, 1])))
