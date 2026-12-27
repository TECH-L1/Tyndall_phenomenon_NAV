"""COUNTERFACTUAL (post-hoc, exploratory): same estimator as run_h6b, but association ignores weak candidates.
Rule: for each surveyed source, among gated blobs keep those with peak >= PEAK_FRAC * (largest gated peak), then
nearest-by-NIS. Nothing else changes. Used only to test whether weak decoy blobs near the source cause divergence."""
import json, math, pathlib, sys
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h6b as R
import eskf as E
import simdata as S

PEAK_FRAC = 0.5


def frame_update_cf(st, run, i, use_beam, rng):
    det = R.detections(run)
    acc_pt = acc_ang = mis = 0
    for cam in ('left', 'right'):
        blobs = det[cam][i]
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
            if cand:
                pmax = max(c[3] for c in cand)
                pairs += [(c[0], c[1], c[2]) for c in cand if c[3] >= PEAK_FRAC * pmax]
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


R.frame_update = frame_update_cf  # run_one resolves frame_update from the R module at call time

if __name__ == '__main__':
    runs = sys.argv[1:]
    jobs = [(r, e, s) for r in runs for e in ('B1', 'B2') for s in range(30)]
    with Pool(6) as p:
        res = p.map(R.run_one, jobs, chunksize=4)
    out = pathlib.Path(__file__).parents[1] / 'results_posthoc'
    (out / 'counterfactual_peakfilter.json').write_text(json.dumps(res))
    print('records', len(res))
