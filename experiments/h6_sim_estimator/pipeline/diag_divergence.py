"""DIAGNOSTIC (exploratory): trace when and why selected seeds diverge. Reuses run_h6b components; changes nothing in them."""
import math, sys, json
import numpy as np
sys.path.insert(0, '.')
import run_h6b as R
import eskf as E
import simdata as S

def trace(run, est, seed, verbose_frames=()):
    t, gp, gq, gv = S.ground_truth()
    gyro, acc = S.noisy_imu(1000 + seed)
    rng_init = np.random.default_rng(2000 + seed)
    rng_det = np.random.default_rng(3000 + seed)
    st = R.make_filter(rng_init, gp[0], gq[0])
    det = R.detections(run)
    log = []
    first_bad = None
    for i in range(S.N_FRAMES):
        if i > 0:
            for k in range(5 * (i - 1), 5 * i):
                st.propagate(gyro[k], acc[k], S.DT_IMU)
        if i <= R.ZUPT_END_FRAME:
            st.zupt(R.ZUPT_SIGMA)
        # association diagnostics BEFORE the update (same rule as run_h6b.frame_update)
        assoc = []
        for cam in ('left', 'right'):
            blobs = det[cam][i]
            pairs = []
            for si, s in enumerate(R.SRC):
                pr, H = E.point_pixel(st, s['p'], S.K, S.BASELINE, S.R_OC_B, cam)
                Sm = H @ st.P @ H.T + np.eye(2) * R.SIG_PX ** 2
                Si = np.linalg.inv(Sm)
                for bi, b in enumerate(blobs):
                    r = np.array([b['u'], b['v']]) - pr
                    nis = float(r @ Si @ r)
                    if nis <= R.GATE_PT:
                        pairs.append((nis, si, bi))
            pairs.sort()
            us, ub = set(), set()
            for nis, si, bi in pairs:
                if si in us or bi in ub: continue
                us.add(si); ub.add(bi)
                b = blobs[bi]
                ou = R.oracle().get((i, cam, si))
                active = si in R.CFG_RUNS[run]['active']
                d = None if ou is None else math.hypot(ou[0] - b['u'], ou[1] - b['v'])
                # which TRUE source (oracle) is this blob nearest to?
                near = None
                for sj in R.CFG_RUNS[run]['active']:
                    oj = R.oracle().get((i, cam, sj))
                    dj = math.hypot(oj[0] - b['u'], oj[1] - b['v'])
                    if near is None or dj < near[1]: near = (sj, dj)
                assoc.append((cam, si, bi, round(nis, 2), None if d is None else round(d, 1), near))
        a, b_, m = R.frame_update(st, run, i, est == 'B2', np.random.default_rng(3000 + seed + 100000 * 0) if False else rng_det)
        perr = float(np.linalg.norm(st.p - gp[i])); aerr = S.attitude_error_deg(st.q, gq[i])
        log.append((i, perr, aerr, a, m, assoc))
        if first_bad is None and perr > 0.10:
            first_bad = i
    return log, first_bad

if __name__ == '__main__':
    run = sys.argv[1]; est = sys.argv[2]
    for seed in map(int, sys.argv[3:]):
        log, fb = trace(run, est, seed)
        perr = np.array([l[1] for l in log])
        print(f'== {run} {est} seed {seed}: max pos err {perr.max():.2f} m, rmse(10-20s) {np.sqrt(np.mean(perr[200:]**2)):.3f}, first frame >0.10 m: {fb}')
        if fb is not None:
            lo = max(0, fb - 3)
            for l in log[lo:fb + 2]:
                i, pe, ae, a, m, assoc = l
                bad = [x for x in assoc if x[4] is None or x[4] > 5 or x[5][0] != x[1]]
                print(f'  frame {i}: pos {pe:.3f} att {ae:.2f} acc {a} mis {m}; suspicious assoc (cam, src, blob, nis, oracle-dist, nearest-true-src): {bad}')
        # summary of mismatch types over the whole run
        wrong_id = sum(1 for l in log for x in l[5] if x[5][0] != x[1] and x[4] is not None and x[4] > 5)
        false_blob = sum(1 for l in log for x in l[5] if x[4] is not None and x[4] > 5 and x[5][1] > 5)
        print(f'  assoc>5px total: {sum(1 for l in log for x in l[5] if x[4] is None or x[4] > 5)}, of which blob far from any true source (>5 px): {false_blob}, wrong source identity (blob near another true source): {wrong_id}')
