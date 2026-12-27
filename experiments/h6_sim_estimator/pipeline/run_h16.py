"""H16 runner: beam direction about the filter-predicted source pixel (S1) and temporal median consistency (S4), versus the current method (A).
Measured ADIS16448 IMU noise, matched Q (as H15R), rule R1, sigma_px 1 px unless stated, seeds 1100-1129.
Settings: A  = origin at the detected core centre, per-frame measurement (current method)
          S1 = origin at the predicted source pixel (state after the point update); the detected centre feeds only the point measurement
          S4 = A + temporal median of the last 3 raw angles per (source, camera) with a 5 deg consistency gate
          S14 = S1 + S4
Detection and injected noise streams are deterministic per (seed, frame, camera, source) so settings are paired.
usage: python -I run_h16.py --out DIR [--smoke | --selftest]"""
import argparse, json, math, pathlib, sys
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h7 as H
import run_h6b as R
import eskf as E
import simdata as S
import traj_ctx as C
import run_imu_realnoise as N
import detect as D
import make_h16_cache as MC

Q_REAL = (7.3e-4, 3.6e-3, 1e-5, 1e-4)
TRAJ = ['T1', 'T2', 'T3', 'T4']
SEEDS = list(range(1100, 1130))
SETTINGS = {'A': ('det', False), 'S1': ('pred', False), 'S4': ('det', True), 'S14': ('pred', True)}
OFFS = [('none', 0.0), ('u', 1.0), ('u', 2.0), ('u', 5.0), ('v', 2.0), ('v', 5.0)]
CAMI = {'left': 0, 'right': 1}
SMOOTH_GATE = math.radians(5.0)
_CACHE = {}
CFG = dict(origin='det', smooth=False, off=(0.0, 0.0), seed=0)
HIST = {}


def cache(run):
    key = (C._STATE['name'], run)
    if key not in _CACHE:
        _CACHE[key] = json.loads((MC.OUT / key[0] / f'{run}.json').read_text())
    return _CACHE[key]


def dir_from_mom(mom, delta):
    """Beam direction (rad) of the uncentred second moment about the origin centre + delta; None if the anisotropy test fails."""
    sw, sx, sy, sxx, sxy, syy, npix = mom
    mean = np.array([sx, sy]) / sw
    M = np.array([[sxx, sxy], [sxy, syy]]) / sw
    d = np.asarray(delta, float)
    M2 = M - np.outer(d, mean) - np.outer(mean, d) + np.outer(d, d)
    mean2 = mean - d
    ev, evec = np.linalg.eigh(M2)
    if ev[0] <= 1e-9 or ev[1] / ev[0] < D.SHAFT_MIN_ANISO:
        return None
    dv = evec[:, 1]
    if mean2 @ dv < 0:
        dv = -dv
    return math.atan2(dv[1], dv[0])


def frame_update(st, run, i, use_beam, rng, rule):
    det = cache(run)
    acc_pt = acc_ang = mis = 0
    dx, dy = CFG['off']
    for cam in ('left', 'right'):
        raw = det[cam][i]
        if not raw:
            continue
        blobs = [dict(b, u0=b['u'], v0=b['v'], u=b['u'] + dx, v=b['v'] + dy) for b in raw]
        pairs = []
        for si, s in enumerate(R.SRC):
            pr, H_ = E.point_pixel(st, s['p'], S.K, S.BASELINE, S.R_OC_B, cam)
            Si = np.linalg.inv(H_ @ st.P @ H_.T + np.eye(2) * R.SIG_PX ** 2)
            cand = []
            for bi, b in enumerate(blobs):
                r = np.array([b['u'], b['v']]) - pr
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
            z = np.array([b['u'], b['v']]) + np.random.default_rng([CFG['seed'], i, CAMI[cam], si, 0]).normal(0, R.ADD_PX, 2)
            pr, H_ = E.point_pixel(st, R.SRC[si]['p'], S.K, S.BASELINE, S.R_OC_B, cam)
            ok, _ = st.update(z - pr, H_, np.eye(2) * R.SIG_PX ** 2, R.GATE_PT)
            if not ok:
                continue
            acc_pt += 1
            ou = R.oracle().get((i, cam, si))
            if (si not in R.CFG_RUNS[run]['active']) or ou is None or math.hypot(ou[0] - b['u'], ou[1] - b['v']) > 5.0:
                mis += 1
            if use_beam and b['mom'] is not None:
                if CFG['origin'] == 'pred':
                    pr2, _ = E.point_pixel(st, R.SRC[si]['p'], S.K, S.BASELINE, S.R_OC_B, cam)
                    delta = (pr2[0] - b['u0'], pr2[1] - b['v0'])
                else:
                    delta = (dx, dy)
                th_det = dir_from_mom(b['mom'], delta)
                if th_det is None:
                    continue
                th_raw = th_det + np.random.default_rng([CFG['seed'], i, CAMI[cam], si, 1]).normal(0, R.ADD_THETA)
                th_m = th_raw
                if CFG['smooth']:
                    h = [x for x in HIST.get((si, cam), []) if x[0] >= i - 2] + [(i, th_raw)]
                    HIST[(si, cam)] = h
                    if len(h) == 3 and [x[0] for x in h] == [i - 2, i - 1, i]:
                        vals = [th_raw + E.wrap(x[1] - th_raw) for x in h]
                        if max(vals) - min(vals) > SMOOTH_GATE:
                            continue
                        th_m = float(np.median(vals))
                th_p, Hl, length = E.line_angle(st, R.SRC[si]['p'], R.SRC[si]['d'], S.K, S.BASELINE, S.R_OC_B, cam)
                _, Xc1, _, _ = E._project(st.p, st.q, R.SRC[si]['p'], S.K, S.BASELINE, S.R_OC_B, cam)
                _, Xc2, _, _ = E._project(st.p, st.q, R.SRC[si]['p'] + R.SRC[si]['d'], S.K, S.BASELINE, S.R_OC_B, cam)
                if length >= R.MIN_LINE_PX and Xc1[2] > 0.1 and Xc2[2] > 0.1:
                    ok2, _ = st.update(np.array([E.wrap(th_m - th_p)]), Hl, np.array([[R.SIG_THETA ** 2]]), R.GATE_ANG)
                    acc_ang += int(ok2)
    return acc_pt, acc_ang, mis


H.frame_update = frame_update


def job(a):
    part, traj, run, est, setting, dname, mag, sig, seed = a
    if C._STATE.get('name') != traj:
        C.set_trajectory(traj)
    S.noisy_imu = N.real_noisy_imu
    R.Q_PARAMS = Q_REAL
    R.SIG_PX = sig
    origin, smooth = SETTINGS[setting]
    CFG.update(origin=origin, smooth=smooth, off=((mag, 0.0) if dname == 'u' else (0.0, mag) if dname == 'v' else (0.0, 0.0)), seed=seed)
    HIST.clear()
    r = H.run_one((run, est, seed, 'R1', 1.0))
    r.update(part=part, traj=traj, setting=setting, dir=dname, mag=mag, sig=sig)
    return r


def build_jobs():
    jobs = []
    for t in TRAJ:
        for s in SEEDS:
            for run in ('medium_pair_wide', 'medium_pair_narrow'):                       # part 1
                jobs.append((1, t, run, 'B1', 'A', 'none', 0.0, 1.0, s))
                for st in SETTINGS:
                    jobs.append((1, t, run, 'B2', st, 'none', 0.0, 1.0, s))
            for run in ('medium_repeat2', 'medium_missing3'):                            # part 3
                jobs.append((3, t, run, 'B1', 'A', 'none', 0.0, 1.0, s))
                for st in SETTINGS:
                    jobs.append((3, t, run, 'B2', st, 'none', 0.0, 1.0, s))
            for sg in (1.0, 3.0):                                                        # part 4, descriptive
                jobs.append((4, t, 'high_all4', 'B1', 'A', 'none', 0.0, sg, s))
                for st in SETTINGS:
                    jobs.append((4, t, 'high_all4', 'B2', st, 'none', 0.0, sg, s))
    for s in SEEDS:                                                                      # part 2, T1 offsets
        for run in ('medium_pair_narrow', 'medium_repeat2'):
            for dname, mag in OFFS:
                jobs.append((2, 'T1', run, 'B1', 'A', dname, mag, 1.0, s))
                for st in SETTINGS:
                    jobs.append((2, 'T1', run, 'B2', st, dname, mag, 1.0, s))
    return jobs


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--smoke', action='store_true')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        C.set_trajectory('T1'); d = cache('medium_pair_narrow'); n = bad = 0
        for eye in ('left', 'right'):
            for i in range(0, 400, 11):
                for b in d[eye][i]:
                    if b['mom'] is not None and b['shaft'] is not None:
                        th = dir_from_mom(b['mom'], (0.0, 0.0)); n += 1
                        if th is None or abs(E.wrap(th - b['shaft']['theta'])) > 1e-7:
                            bad += 1
        print('selftest: moment direction vs detector angle, mismatches', bad, 'of', n)
        sys.exit(0)
    jobs = build_jobs()
    if a.smoke:
        jobs = jobs[:2]
    print('jobs', len(jobs), flush=True)
    with Pool(6) as p:
        res = p.map(job, jobs, chunksize=20)
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / 'h16.json').write_text(json.dumps(res))
    print('wrote', len(res))
