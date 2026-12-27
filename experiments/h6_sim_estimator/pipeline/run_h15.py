"""H15 runner: assumed point noise sigma_px (1, 2, 3 px) in low, medium and high fog, four trajectories, fresh seeds 900-929.
Rule R1, estimators B1 and B2 (B0 once per trajectory). The beam noise (3 deg) and everything else follow H8.
usage: python -I run_h15.py --out DIR [--smoke]"""
import argparse, json, pathlib, sys
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h7 as H
import run_h6b as R
import traj_ctx as C

TRAJ = ['T1', 'T2', 'T3', 'T4']
RUNS = ['low_all4', 'medium_repeat2', 'medium_pair_narrow', 'high_all4']
SIGMAS = [1.0, 2.0, 3.0]
SEEDS = list(range(900, 930))


def job(a):
    traj, run, est, sig, seed = a
    if C._STATE.get('name') != traj:
        C.set_trajectory(traj)
    R.SIG_PX = sig
    r = H.run_one((run, est, seed, 'R1', 1.0))
    r.update(traj=traj, sig=sig)
    return r


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--smoke', action='store_true')
    a = ap.parse_args()
    jobs = []
    for traj in TRAJ:
        jobs += [(traj, 'medium_repeat2', 'B0', 1.0, s) for s in SEEDS]
        for run in RUNS:
            for est in ('B1', 'B2'):
                for sig in SIGMAS:
                    jobs += [(traj, run, est, sig, s) for s in SEEDS]
    if a.smoke:
        jobs = jobs[:2]
    with Pool(6) as p:
        res = p.map(job, jobs, chunksize=30)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'h15.json').write_text(json.dumps(res))
    print('wrote', len(res))
