"""H11 runner: beam-geometry association rules R3a / R3b against R1 (H7) on cached detections.

Rules (association step only; estimator, detector, noise and evaluation are unchanged):
  R1  : keep gated candidates with peak >= 0.5 x largest gated peak (as H7).
  R3a : drop every gated candidate that lies DOWNSTREAM of another gated candidate along the predicted beam direction.
  R3b : R1 first, then R3a on what is left.
A candidate k is downstream of candidate j when, with d = c_k - c_j and u the predicted image direction of the beam
(away from the source): 4 px <= d.u <= 100 px and |d x u| <= 10 px. The rule is skipped for a source when its predicted
projected beam segment is shorter than 15 px or a segment end is behind the camera (same gate as the beam measurement).
usage: python -I run_h11.py --mode grid|h8med|axis --out DIR [--seed0 500 --seeds 30]
"""
import argparse, json, math, pathlib, sys
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h7 as H
import run_h6b as R
import run_h10 as H10
import run_h9 as H9
import eskf as E
import simdata as S

TAU = 10.0        # px, perpendicular tolerance of the beam line
S_MIN, S_MAX = 4.0, 100.0   # px, along-beam separation range for "downstream"


def drop_downstream(cands, u):
    """cands: list of (nis, si, bi, peak, uv); returns the list without downstream candidates."""
    keep = []
    for k in cands:
        down = False
        for j in cands:
            if j is k:
                continue
            d = np.array(k[4]) - np.array(j[4])
            s = float(d @ u)
            e = abs(float(d[0] * u[1] - d[1] * u[0]))
            if S_MIN <= s <= S_MAX and e <= TAU:
                down = True
                break
        if not down:
            keep.append(k)
    return keep


def frame_update(st, run, i, use_beam, rng, rule):
    det = R.detections(run)
    acc_pt = acc_ang = mis = 0
    for cam in ('left', 'right'):
        blobs = det[cam][i]
        if not blobs:
            continue
        pairs = []
        for si, s in enumerate(R.SRC):
            pr, Hm = E.point_pixel(st, s['p'], S.K, S.BASELINE, S.R_OC_B, cam)
            Si = np.linalg.inv(Hm @ st.P @ Hm.T + np.eye(2) * R.SIG_PX ** 2)
            cand = []
            for bi, b in enumerate(blobs):
                r = np.array([b['u'], b['v']]) - pr
                nis = float(r @ Si @ r)
                if nis <= R.GATE_PT:
                    cand.append((nis, si, bi, b['peak'], (b['u'], b['v'])))
            if cand and rule in ('R1', 'R3b'):
                pmax = max(c[3] for c in cand)
                cand = [c for c in cand if c[3] >= H.PEAK_FRAC * pmax]
            if len(cand) >= 2 and rule in ('R3a', 'R3b'):
                th, _, length = E.line_angle(st, s['p'], s['d'], S.K, S.BASELINE, S.R_OC_B, cam)
                _, Xc1, _, _ = E._project(st.p, st.q, s['p'], S.K, S.BASELINE, S.R_OC_B, cam)
                _, Xc2, _, _ = E._project(st.p, st.q, s['p'] + s['d'], S.K, S.BASELINE, S.R_OC_B, cam)
                if length >= R.MIN_LINE_PX and Xc1[2] > 0.1 and Xc2[2] > 0.1:
                    cand = drop_downstream(cand, np.array([math.cos(th), math.sin(th)]))
            pairs += [(c[0], c[1], c[2]) for c in cand]
        pairs.sort()
        used_s, used_b = set(), set()
        for nis, si, bi in pairs:
            if si in used_s or bi in used_b:
                continue
            used_s.add(si); used_b.add(bi)
            b = blobs[bi]
            z = np.array([b['u'], b['v']]) + rng.normal(0, R.ADD_PX, 2)
            pr, Hm = E.point_pixel(st, R.SRC[si]['p'], S.K, S.BASELINE, S.R_OC_B, cam)
            ok, _ = st.update(z - pr, Hm, np.eye(2) * R.SIG_PX ** 2, R.GATE_PT)
            if not ok:
                continue
            acc_pt += 1
            ou = R.oracle().get((i, cam, si))
            if (si not in R.CFG_RUNS[run]['active']) or ou is None or math.hypot(ou[0] - b['u'], ou[1] - b['v']) > 5.0:
                mis += 1
            if use_beam and b['shaft'] is not None:
                th_m = b['shaft']['theta'] + rng.normal(0, R.ADD_THETA)
                th_p, Hl, length = E.line_angle(st, R.SRC[si]['p'], R.SRC[si]['d'], S.K, S.BASELINE, S.R_OC_B, cam)
                _, Xc1, _, _ = E._project(st.p, st.q, R.SRC[si]['p'], S.K, S.BASELINE, S.R_OC_B, cam)
                _, Xc2, _, _ = E._project(st.p, st.q, R.SRC[si]['p'] + R.SRC[si]['d'], S.K, S.BASELINE, S.R_OC_B, cam)
                if length >= R.MIN_LINE_PX and Xc1[2] > 0.1 and Xc2[2] > 0.1:
                    ok2, _ = st.update(np.array([E.wrap(th_m - th_p)]), Hl, np.array([[R.SIG_THETA ** 2]]), R.GATE_ANG)
                    acc_ang += int(ok2)
    return acc_pt, acc_ang, mis


def init(traj):
    H10.init(traj)          # trajectory context + run definitions for generated maps
    H.frame_update = frame_update   # run_one resolves frame_update from run_h7 at call time
    H9.R._SRC0 = list(R.SRC)
    import copy
    H9.R._SRC0 = copy.deepcopy(R.SRC); H9.R._K0 = S.K.copy(); H9.R._B0 = S.BASELINE; H9.R._DET0 = R.detections


def job(a):
    run, est, seed, rule = a[:4]
    factor, level = (a[4], a[5]) if len(a) > 4 else ('none', 0.0)
    r = H9.job((run, est, seed, rule, factor, level))
    return r


GRID_FAIL = ['env_f020_i4500', 'env_f040_i4500', 'env_f080_i1500', 'env_f080_i4500', 'high_all4', 'env_f120_i4500', 'env_f0250_i1500']
GRID_EXTREME = ['env_f0500_i1500', 'env_f0500_i4500', 'env_f1000_i1500', 'env_f1000_i4500']
GRID_USABLE = ['env_f010_i0500', 'low_all4', 'env_f010_i4500', 'env_f020_i0500', 'env_f020_i1500', 'env_f040_i0500', 'medium_repeat2', 'env_f080_i0500', 'env_f120_i0500', 'env_f0250_i4500']
CONTROL = ['gate0', 'medium_off']
H8MED = ['medium_repeat2', 'medium_pair_wide', 'medium_pair_narrow', 'medium_missing3']
AXIS_CELLS = ['env_f040_i4500', 'env_f080_i1500', 'high_all4']


def run_pool(traj, jobs, out, name):
    with Pool(6, initializer=init, initargs=(traj,)) as p:
        res = p.map(job, jobs, chunksize=6)
    for r in res:
        r['traj'] = traj
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    (out / name).write_text(json.dumps(res)); print('wrote', name, len(res))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--mode', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--seed0', type=int, default=500); ap.add_argument('--seeds', type=int, default=30)
    a = ap.parse_args()
    seeds = [a.seed0 + s for s in range(a.seeds)]
    if a.mode == 'grid':
        jobs = [('low_all4', 'B0', s, 'R1') for s in seeds]
        for run in GRID_FAIL + GRID_EXTREME + GRID_USABLE + CONTROL:
            for est in ('B1', 'B2'):
                for rule in ('R1', 'R3a', 'R3b'):
                    jobs += [(run, est, s, rule) for s in seeds]
        run_pool('T4', jobs, a.out, 'h11_grid_T4.json')
    elif a.mode == 'h8med':
        for traj in ('T1', 'T2', 'T3', 'T4'):
            jobs = [('medium_repeat2', 'B0', s, 'R1') for s in seeds]
            for run in H8MED:
                for est in ('B1', 'B2'):
                    for rule in ('R1', 'R3b'):
                        jobs += [(run, est, s, rule) for s in seeds]
            run_pool(traj, jobs, a.out, f'h11_h8med_{traj}.json')
    elif a.mode == 'axis':
        jobs = []
        for run in AXIS_CELLS:
            for est in ('B1', 'B2'):
                for rule in ('R1', 'R3a', 'R3b'):
                    for lv in (0.0, 1.0, 2.0):
                        jobs += [(run, est, s, rule, 'src_axis' if lv else 'none', lv) for s in seeds]
        run_pool('T4', jobs, a.out, 'h11_axis_T4.json')
