"""H6 runner: B0 (IMU+ZUPT), B1 (+ source points), B2 (+ beam-shaft direction) on cached detections.

usage: python -I run_h6.py [--seeds N] [--out DIR] run_id [run_id ...]
Estimator inputs: detector cache, IMU, surveyed source map + beam axes, calibration.
Oracle projections and GT are used only for evaluation and association diagnostics.
All constants below are fixed by protocol.md (sec. 2 and 5).
"""
import argparse
import json
import math
import pathlib
import sys
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import eskf as E  # noqa: E402
import simdata as S  # noqa: E402

# ---- fixed constants (protocol.md) ----
SIG_PX = 1.0                    # assumed point noise [px]
SIG_THETA = math.radians(3.0)   # assumed beam-direction noise [rad]
ADD_PX = 0.5                    # noise added to detected centroids [px]
ADD_THETA = math.radians(1.0)   # noise added to detected shaft angles [rad]
GATE_PT = 9.21                  # chi2 99 %, 2 dof
GATE_ANG = 6.63                 # chi2 99 %, 1 dof
MIN_LINE_PX = 15.0              # min projected length of the 1 m beam segment
ZUPT_SIGMA = 0.01
ZUPT_END_FRAME = 100            # t <= 5 s
EVAL_START = 200                # t >= 10 s
P0_POS, P0_VEL, P0_ATT = 0.05, 0.01, math.radians(1.0)
P0_BG, P0_BA = 2e-3, 5e-2
Q_PARAMS = (1e-4, 2e-3, 1e-5, 1e-4)  # gyro nd, accel nd, gyro rw, accel rw

SIM = S.SIM
SRC = S.sources()
CFG_RUNS = S.runs()
_ORACLE = None


def oracle():
    """(frame, eye, src_idx) -> (u, v). Evaluation/diagnostics only."""
    global _ORACLE
    if _ORACLE is None:
        _ORACLE = {}
        rows = np.genfromtxt(SIM / 'outputs/sensors/oracle_projection.csv', delimiter=',', skip_header=1, dtype=None, encoding='utf-8')
        for fr, eye, sid, u, v, d, fov in rows:
            _ORACLE[(int(fr), eye, int(sid.split('_')[1]) - 1)] = (u, v)
    return _ORACLE


_DET = {}


def detections(run):
    if run not in _DET:
        _DET[run] = json.loads((SIM / 'outputs/detections_b' / f'{run}.json').read_text())
    return _DET[run]


def make_filter(rng, gt_p, gt_q):
    q0 = E.qmul(gt_q, E.qexp(rng.normal(0, P0_ATT, 3)))
    p0 = gt_p + rng.normal(0, P0_POS, 3)
    v0 = rng.normal(0, P0_VEL, 3)
    P0 = np.diag([P0_POS ** 2] * 3 + [P0_VEL ** 2] * 3 + [P0_ATT ** 2] * 3 + [P0_BG ** 2] * 3 + [P0_BA ** 2] * 3)
    return E.ESKF(p0, v0, q0, np.zeros(3), np.zeros(3), P0, *Q_PARAMS)


def frame_update(st, run, i, use_beam, rng):
    """Association by Mahalanobis distance on the IMU-propagated prediction; sequential EKF updates."""
    det = detections(run)
    acc_pt = acc_ang = mis = 0
    for cam in ('left', 'right'):
        blobs = det[cam][i]
        if not blobs:
            continue
        # candidate pairs (source, blob) with their pre-update NIS
        pairs = []
        for si, s in enumerate(SRC):
            pr, H = E.point_pixel(st, s['p'], S.K, S.BASELINE, S.R_OC_B, cam)
            Sm = H @ st.P @ H.T + np.eye(2) * SIG_PX ** 2
            Si = np.linalg.inv(Sm)
            for bi, b in enumerate(blobs):
                r = np.array([b['u'], b['v']]) - pr
                nis = float(r @ Si @ r)
                if nis <= GATE_PT:
                    pairs.append((nis, si, bi))
        pairs.sort()
        used_s, used_b = set(), set()
        for nis, si, bi in pairs:
            if si in used_s or bi in used_b:
                continue
            used_s.add(si)
            used_b.add(bi)
            b = blobs[bi]
            z = np.array([b['u'], b['v']]) + rng.normal(0, ADD_PX, 2)
            pr, H = E.point_pixel(st, SRC[si]['p'], S.K, S.BASELINE, S.R_OC_B, cam)
            ok, _ = st.update(z - pr, H, np.eye(2) * SIG_PX ** 2, GATE_PT)
            if not ok:
                continue
            acc_pt += 1
            ou = oracle().get((i, cam, si))
            active = si in CFG_RUNS[run]['active']
            if (not active) or ou is None or math.hypot(ou[0] - b['u'], ou[1] - b['v']) > 5.0:
                mis += 1
            if use_beam and b['shaft'] is not None:
                th_m = b['shaft']['theta'] + rng.normal(0, ADD_THETA)
                th_p, Hl, length = E.line_angle(st, SRC[si]['p'], SRC[si]['d'], S.K, S.BASELINE, S.R_OC_B, cam)
                _, Xc1, _, _ = E._project(st.p, st.q, SRC[si]['p'], S.K, S.BASELINE, S.R_OC_B, cam)
                _, Xc2, _, _ = E._project(st.p, st.q, SRC[si]['p'] + SRC[si]['d'], S.K, S.BASELINE, S.R_OC_B, cam)
                if length >= MIN_LINE_PX and Xc1[2] > 0.1 and Xc2[2] > 0.1:
                    ok2, _ = st.update(np.array([E.wrap(th_m - th_p)]), Hl, np.array([[SIG_THETA ** 2]]), GATE_ANG)
                    acc_ang += int(ok2)
    return acc_pt, acc_ang, mis


def run_one(args):
    run, est, seed = args
    t, gp, gq, gv = S.ground_truth()
    gyro, acc = S.noisy_imu(1000 + seed)
    rng_init = np.random.default_rng(2000 + seed)
    rng_det = np.random.default_rng(3000 + seed)
    st = make_filter(rng_init, gp[0], gq[0])
    perr = np.zeros(S.N_FRAMES)
    aerr = np.zeros(S.N_FRAMES)
    pts = angs = mis = 0
    for i in range(S.N_FRAMES):
        if i > 0:
            for k in range(5 * (i - 1), 5 * i):
                st.propagate(gyro[k], acc[k], S.DT_IMU)
        if i <= ZUPT_END_FRAME:
            st.zupt(ZUPT_SIGMA)
        if est in ('B1', 'B2'):
            a, b, m = frame_update(st, run, i, est == 'B2', rng_det)
            pts += a
            angs += b
            mis += m
        perr[i] = np.linalg.norm(st.p - gp[i])
        aerr[i] = S.attitude_error_deg(st.q, gq[i])
    sl = slice(EVAL_START, S.N_FRAMES)
    return dict(run=run, est=est, seed=seed,
                pos_rmse=float(np.sqrt(np.mean(perr[sl] ** 2))), att_rmse=float(np.sqrt(np.mean(aerr[sl] ** 2))),
                pos_max=float(perr[sl].max()), att_max=float(aerr[sl].max()),
                pos_final=float(perr[-1]), att_final=float(aerr[-1]),
                acc_pt=pts, acc_ang=angs, mis_pt=mis)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('runs', nargs='+')
    ap.add_argument('--seeds', type=int, default=30)
    ap.add_argument('--out', default=str(pathlib.Path(__file__).parents[1] / 'results'))
    ap.add_argument('--ests', default='B0,B1,B2')
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(r, e, s) for r in a.runs for e in a.ests.split(',') for s in range(a.seeds)]
    with Pool(6) as p:
        res = p.map(run_one, jobs, chunksize=4)
    path = out / ('metrics_' + '_'.join(a.runs)[:80] + '.json')
    path.write_text(json.dumps(res))
    print('wrote', path, len(res), 'records')


if __name__ == '__main__':
    main()
