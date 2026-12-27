"""H7 runner: association rules R0 (as H6b), R1 (peak filter), R2 (fragment merge + peak filter) on cached H6b detections.

usage: python -I run_h7.py --rule R1 --scale 1 --seed0 100 --seeds 30 --out DIR run_id [run_id ...]
Everything except the association step and the initial-error scale is identical to run_h6b.py (constants imported).
"""
import argparse, json, math, pathlib, sys
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h6b as R
import eskf as E
import simdata as S

PEAK_FRAC = 0.5       # R1, R2: keep gated candidates with peak >= PEAK_FRAC * largest gated peak
MERGE_DIST = 8.0      # R2: fragments closer than this [px] ...
MERGE_RATIO = 0.8     # ... and with min(peak)/max(peak) >= this are merged (peak-weighted centroid)


def merge_fragments(blobs):
    blobs = sorted(blobs, key=lambda b: -b['peak'])
    out = []
    used = [False] * len(blobs)
    for i, b in enumerate(blobs):
        if used[i]:
            continue
        group = [b]
        for j in range(i + 1, len(blobs)):
            c = blobs[j]
            if used[j]:
                continue
            if math.hypot(b['u'] - c['u'], b['v'] - c['v']) <= MERGE_DIST and c['peak'] / b['peak'] >= MERGE_RATIO:
                group.append(c); used[j] = True
        used[i] = True
        if len(group) == 1:
            out.append(b)
        else:
            w = np.array([g['peak'] for g in group])
            u = float((w * np.array([g['u'] for g in group])).sum() / w.sum())
            v = float((w * np.array([g['v'] for g in group])).sum() / w.sum())
            out.append(dict(u=u, v=v, peak=b['peak'], area=sum(g['area'] for g in group), shaft=b['shaft']))
    return out


def frame_update(st, run, i, use_beam, rng, rule):
    det = R.detections(run)
    acc_pt = acc_ang = mis = 0
    for cam in ('left', 'right'):
        blobs = det[cam][i]
        if rule == 'R2':
            blobs = merge_fragments(blobs)
        if not blobs:
            continue
        pairs = []
        for si, s in enumerate(R.SRC):
            pr, H = E.point_pixel(st, s['p'], S.K, S.BASELINE, S.R_OC_B, cam)
            Si = np.linalg.inv(H @ st.P @ H.T + np.eye(2) * R.SIG_PX ** 2)
            cand = []
            for bi, b in enumerate(blobs):
                r = np.array([b['u'], b['v']]) - pr
                nis = float(r @ Si @ r)
                if nis <= R.GATE_PT:
                    cand.append((nis, si, bi, b['peak']))
            if cand and rule in ('R1', 'R2'):
                pmax = max(c[3] for c in cand)
                cand = [c for c in cand if c[3] >= PEAK_FRAC * pmax]
            pairs += [(c[0], c[1], c[2]) for c in cand]
        pairs.sort()
        used_s, used_b = set(), set()
        for nis, si, bi in pairs:
            if si in used_s or bi in used_b:
                continue
            used_s.add(si); used_b.add(bi)
            b = blobs[bi]
            z = np.array([b['u'], b['v']]) + rng.normal(0, R.ADD_PX, 2)
            pr, H = E.point_pixel(st, R.SRC[si]['p'], S.K, S.BASELINE, S.R_OC_B, cam)
            ok, _ = st.update(z - pr, H, np.eye(2) * R.SIG_PX ** 2, R.GATE_PT)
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


def make_filter(rng, gp, gq, scale):
    q0 = E.qmul(gq, E.qexp(rng.normal(0, R.P0_ATT * scale, 3)))
    p0 = gp + rng.normal(0, R.P0_POS * scale, 3)
    v0 = rng.normal(0, R.P0_VEL, 3)
    P0 = np.diag([(R.P0_POS * scale) ** 2] * 3 + [R.P0_VEL ** 2] * 3 + [(R.P0_ATT * scale) ** 2] * 3 + [R.P0_BG ** 2] * 3 + [R.P0_BA ** 2] * 3)
    return E.ESKF(p0, v0, q0, np.zeros(3), np.zeros(3), P0, *R.Q_PARAMS)


def run_one(args):
    run, est, seed, rule, scale = args
    t, gp, gq, gv = S.ground_truth()
    gyro, acc = S.noisy_imu(1000 + seed)
    rng_init = np.random.default_rng(2000 + seed)
    rng_det = np.random.default_rng(3000 + seed)
    st = make_filter(rng_init, gp[0], gq[0], scale)
    perr = np.zeros(S.N_FRAMES); aerr = np.zeros(S.N_FRAMES)
    pts = angs = mis = 0
    for i in range(S.N_FRAMES):
        if i > 0:
            for k in range(5 * (i - 1), 5 * i):
                st.propagate(gyro[k], acc[k], S.DT_IMU)
        if i <= R.ZUPT_END_FRAME:
            st.zupt(R.ZUPT_SIGMA)
        if est in ('B1', 'B2'):
            a, b, m = frame_update(st, run, i, est == 'B2', rng_det, rule)
            pts += a; angs += b; mis += m
        perr[i] = np.linalg.norm(st.p - gp[i]); aerr[i] = S.attitude_error_deg(st.q, gq[i])
    sl = slice(R.EVAL_START, S.N_FRAMES)
    return dict(run=run, est=est, seed=seed, rule=rule, scale=scale,
                pos_rmse=float(np.sqrt(np.mean(perr[sl] ** 2))), att_rmse=float(np.sqrt(np.mean(aerr[sl] ** 2))),
                pos_max=float(perr[sl].max()), att_max=float(aerr[sl].max()),
                acc_pt=pts, acc_ang=angs, mis_pt=mis)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('runs', nargs='+')
    ap.add_argument('--rule', default='R0'); ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--seed0', type=int, default=100); ap.add_argument('--seeds', type=int, default=30)
    ap.add_argument('--ests', default='B1,B2'); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    jobs = [(r, e, a.seed0 + s, a.rule, a.scale) for r in a.runs for e in a.ests.split(',') for s in range(a.seeds)]
    with Pool(6) as p:
        res = p.map(run_one, jobs, chunksize=4)
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    name = f'h7_{a.rule}_scale{a.scale:g}_{a.ests.replace(",", "")}_{"_".join(a.runs)[:60]}.json'
    (out / name).write_text(json.dumps(res))
    print('wrote', name, len(res))


if __name__ == '__main__':
    main()
