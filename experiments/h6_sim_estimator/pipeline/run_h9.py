"""H9 runner: one-factor-at-a-time sensitivity of B1/B2 to survey (map) errors and camera-model / rectification errors.

The ESTIMATOR is given a wrong model; the rendered detections stay true.
  src_pos  : sigma [m]   gaussian error on every surveyed source position
  src_axis : sigma [deg] random tilt (half-normal angle, random direction) of every surveyed beam axis
  baseline : eps         estimator baseline = B (1 + eps)
  focal    : eps         estimator focal lengths = f (1 + eps)
  rect_v   : dv [px]     right-image detections shifted by +dv in v
  rect_s   : s           right-image horizontal scale about cx: u' = cx + (1+s)(u-cx); shaft angles follow
usage: python -I run_h9.py --traj T4 --seed0 300 --seeds 30 --out DIR
"""
import argparse, copy, json, math, pathlib, sys
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h7 as H
import run_h6b as R
import simdata as S
import traj_ctx as C

LEVELS = {'src_pos': [0.005, 0.01, 0.02, 0.05], 'src_axis': [0.5, 1.0, 2.0, 5.0], 'baseline': [0.01, 0.02, 0.05, 0.10],
          'focal': [0.01, 0.02, 0.05], 'rect_v': [1.0, 2.0, 5.0, 25.0], 'rect_s': [0.005, 0.01, 0.027]}
CONDS = ['medium_repeat2', 'medium_pair_narrow']


def init(traj):
    C.set_trajectory(traj)
    R._SRC0 = copy.deepcopy(R.SRC)
    R._K0 = S.K.copy(); R._B0 = S.BASELINE; R._DET0 = R.detections


def perturb_sources(seed, sp, sa):
    rng = np.random.default_rng(5000 + seed)
    out = []
    for s in R._SRC0:
        p = s['p'] + (rng.normal(0, sp, 3) if sp > 0 else 0)
        d = s['d'].copy()
        if sa > 0:
            u = rng.normal(size=3); u -= u.dot(d) * d; u /= np.linalg.norm(u)
            a = abs(rng.normal(0, math.radians(sa)))
            d = d * math.cos(a) + u * math.sin(a)
        out.append(dict(id=s['id'], p=p, d=d / np.linalg.norm(d)))
    return out


def rect_detections(run, dv, sc):
    base = R._DET0(run)
    cx = S.K[0, 2]
    right = []
    for frame in base['right']:
        nf = []
        for b in frame:
            b2 = dict(b); b2['u'] = cx + (1 + sc) * (b['u'] - cx); b2['v'] = b['v'] + dv
            if b['shaft'] is not None:
                th = b['shaft']['theta']; sh = dict(b['shaft']); sh['theta'] = math.atan2(math.sin(th), (1 + sc) * math.cos(th)); b2['shaft'] = sh
            nf.append(b2)
        right.append(nf)
    return {'left': base['left'], 'right': right}


def job(a):
    run, est, seed, rule, factor, level = a
    sp = level if factor == 'src_pos' else 0.0
    sa = level if factor == 'src_axis' else 0.0
    R.SRC = perturb_sources(seed, sp, sa) if (sp or sa) else R._SRC0
    S.K = R._K0.copy(); S.BASELINE = R._B0
    if factor == 'baseline': S.BASELINE = R._B0 * (1 + level)
    if factor == 'focal': S.K[0, 0] = R._K0[0, 0] * (1 + level); S.K[1, 1] = R._K0[1, 1] * (1 + level)
    if factor in ('rect_v', 'rect_s'):
        cache = {}
        dv = level if factor == 'rect_v' else 0.0; sc = level if factor == 'rect_s' else 0.0
        def det(run_):
            if run_ not in cache: cache[run_] = rect_detections(run_, dv, sc)
            return cache[run_]
        R.detections = det
    else:
        R.detections = R._DET0
    r = H.run_one((run, est, seed, rule, 1.0))
    R.SRC = R._SRC0; S.K = R._K0.copy(); S.BASELINE = R._B0; R.detections = R._DET0
    r['factor'] = factor; r['level'] = level
    return r


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--traj', required=True); ap.add_argument('--seed0', type=int, default=300)
    ap.add_argument('--seeds', type=int, default=30); ap.add_argument('--out', required=True); ap.add_argument('--factors', default=','.join(LEVELS))
    a = ap.parse_args()
    jobs = [('medium_repeat2', 'B0', a.seed0 + s, 'R1', 'none', 0.0) for s in range(a.seeds)]
    for run in CONDS:
        for est in ('B1', 'B2'):
            jobs += [(run, est, a.seed0 + s, 'R1', 'none', 0.0) for s in range(a.seeds)]
    for f in a.factors.split(','):
        for lv in LEVELS[f]:
            for run in CONDS:
                for est in ('B1', 'B2'):
                    jobs += [(run, est, a.seed0 + s, 'R1', f, lv) for s in range(a.seeds)]
    with Pool(6, initializer=init, initargs=(a.traj,)) as p:
        res = p.map(job, jobs, chunksize=6)
    for r in res: r['traj'] = a.traj
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / f'h9_{a.traj}.json').write_text(json.dumps(res)); print('wrote', len(res))
