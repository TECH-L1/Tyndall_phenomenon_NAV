"""H13 runner: sensitivity to a biased core centre; beam direction by M0 (current) vs M1 (line fit). Rule R1, trajectory T1.
usage: python -I run_h13.py --out DIR [--seed0 700 --seeds 30]"""
import argparse, json, pathlib, sys
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h7 as H
import run_h6b as R
import traj_ctx as C
import make_offset_cache as MC

CONDS = ['medium_repeat2', 'medium_pair_narrow']
_CACHE = {}


def init():
    C.set_trajectory('T1')


def cache(run):
    if run not in _CACHE:
        _CACHE[run] = json.loads((MC.OUT / f'{run}.json').read_text())
    return _CACHE[run]


def job(a):
    run, est, method, dname, mag, seed = a
    R.detections = lambda r_: cache(r_)[f'{method}|{dname}|{mag:g}']
    r = H.run_one((run, est, seed, 'R1', 1.0))
    r.update(method=method, dir=dname, mag=mag)
    return r


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--seed0', type=int, default=700)
    ap.add_argument('--seeds', type=int, default=30)
    ap.add_argument('--smoke', action='store_true')
    a = ap.parse_args()
    seeds = [a.seed0 + s for s in range(a.seeds)]
    jobs = [('medium_repeat2', 'B0', 'M0', 'none', 0.0, s) for s in seeds]
    for run in CONDS:
        for dname, mag in MC.VARIANTS:
            for s in seeds:
                jobs.append((run, 'B1', 'M0', dname, mag, s))
                for m in ('M0', 'M1'):
                    jobs.append((run, 'B2', m, dname, mag, s))
    if a.smoke:
        jobs = jobs[:2]
    with Pool(6, initializer=init) as p:
        res = p.map(job, jobs, chunksize=6)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'h13_T1.json').write_text(json.dumps(res))
    print('wrote', len(res))
