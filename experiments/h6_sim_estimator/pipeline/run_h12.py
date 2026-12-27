"""H12 runner: survey errors treated as uncertainty in the filter (map states).

Filters (all use rule R1, all share seeds and initial states):
  F0 : H9 baseline, no map states (perfect-survey assumption).
  F1 : consider (Schmidt-Kalman) map states, prior = the survey error actually applied in the run (floor 5 mm / 0.5 deg).
  F2 : estimate map states, same informed prior.
  F3 : estimate map states, GENERIC prior 2 cm / 2 deg at every level (including no error).
The estimator is given the PERTURBED survey (as in H9) and true detections.
usage: python -I run_h12.py --out DIR [--seed0 600 --seeds 30]
"""
import argparse, json, math, pathlib, sys
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h7 as H
import run_h6b as R
import run_h9 as H9
import run_h11 as H11
import eskf as E
import eskf_map as EM
import simdata as S

FLOOR_POS, FLOOR_AX = 0.005, 0.5
GENERIC_POS, GENERIC_AX = 0.02, 2.0
EPS = 1e-6
FACTORS = {'src_pos': [0.01, 0.02, 0.05], 'src_axis': [1.0, 2.0, 5.0]}
CONDS = ['medium_repeat2', 'medium_pair_narrow']


def init(traj):
    H11.init(traj)


def _map_cols(st, si):
    return st.pos_slice(si), st.axis_slice(si)


def fu12(st, run, i, use_beam, rng):
    det = R.detections(run)
    N = st.P.shape[0]
    acc_pt = acc_ang = mis = 0

    def point_H(si, cam):
        p_s, d_s = st.src(si)
        pix, Xc, Xb, Rm = E._project(st.p, st.q, p_s, S.K, S.BASELINE, S.R_OC_B, cam)
        Hm = E.point_pixel(st, p_s, S.K, S.BASELINE, S.R_OC_B, cam)[1]
        JX = E._dpix_dX(S.K, Xc) @ (S.R_OC_B @ Rm.T)
        Hf = np.zeros((2, N)); Hf[:, :15] = Hm; Hf[:, st.pos_slice(si)] = JX
        return pix, Hf, p_s, d_s

    for cam in ('left', 'right'):
        blobs = det[cam][i]
        if not blobs:
            continue
        pairs = []
        for si in range(st.n):
            pix, Hf, p_s, d_s = point_H(si, cam)
            Si = np.linalg.inv(Hf @ st.P @ Hf.T + np.eye(2) * R.SIG_PX ** 2)
            cand = []
            for bi, b in enumerate(blobs):
                r = np.array([b['u'], b['v']]) - pix
                nis = float(r @ Si @ r)
                if nis <= R.GATE_PT:
                    cand.append((nis, si, bi, b['peak']))
            if cand:
                pmax = max(c[3] for c in cand)
                cand = [c for c in cand if c[3] >= H.PEAK_FRAC * pmax]
            pairs += [(c[0], c[1], c[2]) for c in cand]
        pairs.sort()
        used_s, used_b = set(), set()
        for nis, si, bi in pairs:
            if si in used_s or bi in used_b:
                continue
            used_s.add(si); used_b.add(bi)
            b = blobs[bi]
            z = np.array([b['u'], b['v']]) + rng.normal(0, R.ADD_PX, 2)
            pix, Hf, p_s, d_s = point_H(si, cam)
            ok, _ = st.update(z - pix, Hf, np.eye(2) * R.SIG_PX ** 2, R.GATE_PT)
            if not ok:
                continue
            acc_pt += 1
            ou = R.oracle().get((i, cam, si))
            if (si not in R.CFG_RUNS[run]['active']) or ou is None or math.hypot(ou[0] - b['u'], ou[1] - b['v']) > 5.0:
                mis += 1
            if use_beam and b['shaft'] is not None:
                p_s, d_s = st.src(si)
                th_m = b['shaft']['theta'] + rng.normal(0, R.ADD_THETA)
                th_p, Hl, length = E.line_angle(st, p_s, d_s, S.K, S.BASELINE, S.R_OC_B, cam)
                _, Xc1, _, _ = E._project(st.p, st.q, p_s, S.K, S.BASELINE, S.R_OC_B, cam)
                _, Xc2, _, _ = E._project(st.p, st.q, p_s + d_s, S.K, S.BASELINE, S.R_OC_B, cam)
                if length >= R.MIN_LINE_PX and Xc1[2] > 0.1 and Xc2[2] > 0.1:
                    Hf = np.zeros((1, N)); Hf[:, :15] = Hl
                    ps, asl = st.pos_slice(si), st.axis_slice(si)
                    for k in range(3):
                        pp = p_s.copy(); pp[k] += EPS
                        Hf[0, ps.start + k] = E.wrap(E.line_angle(st, pp, d_s, S.K, S.BASELINE, S.R_OC_B, cam)[0] - th_p) / EPS
                    for k in range(2):
                        a2 = st.a[si].copy(); a2[k] += EPS
                        _, d2 = st.src(si, a=a2)
                        Hf[0, asl.start + k] = E.wrap(E.line_angle(st, p_s, d2, S.K, S.BASELINE, S.R_OC_B, cam)[0] - th_p) / EPS
                    ok2, _ = st.update(np.array([E.wrap(th_m - th_p)]), Hf, np.array([[R.SIG_THETA ** 2]]), R.GATE_ANG)
                    acc_ang += int(ok2)
    return acc_pt, acc_ang, mis


def map_errors(srcs_est, srcs_true):
    pe = [np.linalg.norm(a[0] - b['p']) for a, b in zip(srcs_est, srcs_true)]
    ae = [math.degrees(math.acos(max(-1, min(1, float(a[1] @ b['d']))))) for a, b in zip(srcs_est, srcs_true)]
    return float(np.sqrt(np.mean(np.square(pe)))), float(np.mean(ae))


def run_map(run, est, seed, filt, factor, level):
    sp = level if factor == 'src_pos' else 0.0
    sa = level if factor == 'src_axis' else 0.0
    true = H9.R._SRC0
    srcs = H9.perturb_sources(seed, sp, sa) if (sp or sa) else true
    if filt == 'F3':
        sig_p, sig_a = GENERIC_POS, GENERIC_AX
    else:
        sig_p, sig_a = (sp if sp > 0 else FLOOR_POS), (sa if sa > 0 else FLOOR_AX)
    mode = 'consider' if filt == 'F1' else 'estimate'
    t, gp, gq, gv = S.ground_truth()
    gyro, acc = S.noisy_imu(1000 + seed)
    st0 = H.make_filter(np.random.default_rng(2000 + seed), gp[0], gq[0], 1.0)
    st = EM.ESKFMap(st0.p, st0.v, st0.q, st0.bg, st0.ba, st0.P, *R.Q_PARAMS, srcs, sig_p, math.radians(sig_a), mode)
    rng = np.random.default_rng(3000 + seed)
    perr = np.zeros(S.N_FRAMES); aerr = np.zeros(S.N_FRAMES)
    pts = angs = mis = 0
    for i in range(S.N_FRAMES):
        if i > 0:
            for k in range(5 * (i - 1), 5 * i):
                st.propagate(gyro[k], acc[k], S.DT_IMU)
        if i <= R.ZUPT_END_FRAME:
            st.zupt(R.ZUPT_SIGMA)
        a_, b_, m_ = fu12(st, run, i, est == 'B2', rng)
        pts += a_; angs += b_; mis += m_
        perr[i] = np.linalg.norm(st.p - gp[i]); aerr[i] = S.attitude_error_deg(st.q, gq[i])
    sl = slice(R.EVAL_START, S.N_FRAMES)
    init_p, init_a = map_errors([(s['p'], s['d']) for s in srcs], true)
    fin_p, fin_a = map_errors([st.src(k) for k in range(st.n)], true)
    return dict(run=run, est=est, seed=seed, rule='R1', filt=filt, factor=factor, level=level,
                pos_rmse=float(np.sqrt(np.mean(perr[sl] ** 2))), att_rmse=float(np.sqrt(np.mean(aerr[sl] ** 2))),
                pos_max=float(perr[sl].max()), att_max=float(aerr[sl].max()), acc_pt=pts, acc_ang=angs, mis_pt=mis,
                map_pos_init=init_p, map_axis_init=init_a, map_pos_final=fin_p, map_axis_final=fin_a)


def job(a):
    run, est, seed, filt, factor, level = a
    if filt == 'F0' or est == 'B0':
        r = H9.job((run, est, seed, 'R1', factor, level))
        r['filt'] = 'F0'
        return r
    r = run_map(run, est, seed, filt, factor, level)
    H9.R.SRC = H9.R._SRC0; H9.R.detections = H9.R._DET0
    return r


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--seed0', type=int, default=600); ap.add_argument('--seeds', type=int, default=30)
    ap.add_argument('--trajs', default='T1,T4'); ap.add_argument('--smoke', action='store_true')
    a = ap.parse_args()
    seeds = [a.seed0 + s for s in range(a.seeds)]
    settings = [('none', 0.0)] + [(f, lv) for f, lvs in FACTORS.items() for lv in lvs]
    for traj in a.trajs.split(','):
        jobs = [('medium_repeat2', 'B0', s, 'F0', 'none', 0.0) for s in seeds]
        for run in CONDS:
            for est in ('B1', 'B2'):
                for filt in ('F0', 'F1', 'F2', 'F3'):
                    for f, lv in settings:
                        jobs += [(run, est, s, filt, f, lv) for s in seeds]
        if a.smoke:
            jobs = [('medium_repeat2', 'B2', seeds[0], 'F2', 'src_pos', 0.01)]
        with Pool(6, initializer=init, initargs=(traj,)) as p:
            res = p.map(job, jobs, chunksize=6)
        for r in res:
            r['traj'] = traj
        out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
        (out / f'h12_{traj}.json').write_text(json.dumps(res)); print('wrote', traj, len(res))
