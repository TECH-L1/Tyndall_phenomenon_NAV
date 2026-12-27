"""Exploratory (post hoc, NOT pre-registered) check: does a larger assumed point noise sigma_px remove the high-fog divergence?
The value 3.0 px was chosen after seeing seeds 200-229 (T4); this run uses NEW seeds 800-829 on all four trajectories.
Conditions: high_all4 (fog 0.12) and medium_repeat2 (0.04, no-harm check), estimators B1 and B2, rule R1, assumed point noise 1.0 (study value) and 3.0 px.
usage: python -I run_sigma_highfog.py --out DIR"""
import argparse, json, pathlib, sys
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h7 as H
import run_h6b as R
import traj_ctx as C

TRAJ = ['T1', 'T2', 'T3', 'T4']
SEEDS = list(range(800, 830))


def job(a):
    traj, run, est, sig, seed = a
    if C._STATE.get('name') != traj:
        C.set_trajectory(traj)
    R.SIG_PX = sig
    r = H.run_one((run, est, seed, 'R1', 1.0))
    r.update(traj=traj, sig=sig)
    return r


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); a = ap.parse_args()
    jobs = []
    for traj in TRAJ:
        for run in ('high_all4', 'medium_repeat2'):
            for est in ('B1', 'B2'):
                for sig in (1.0, 3.0):
                    jobs += [(traj, run, est, sig, s) for s in SEEDS]
    jobs.sort(key=lambda j: j[0])
    with Pool(6) as p:
        res = p.map(job, jobs, chunksize=30)
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / 'sigma_highfog.json').write_text(json.dumps(res)); print('wrote', len(res))
