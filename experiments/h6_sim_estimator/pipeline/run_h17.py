"""H17 runner: larger-amplitude (T5) and faster (T6) trajectories with the current layout, measured IMU noise, matched Q, sigma_px 1 px, seeds 1200-1229.
Conditions as H8: clear_all4, low_all4, medium_repeat2 (B0, B1, B2), medium_pair_wide, medium_pair_narrow, medium_missing3 (B1, B2), medium_off (control), R1;
R0 for the four medium configurations (B1, B2) to show that the association problem exists on these trajectories.
usage: python -I run_h17.py --out DIR [--smoke]"""
import argparse, json, pathlib, sys
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h7 as H
import run_h6b as R
import simdata as S
import traj_ctx as C
import run_imu_realnoise as N

Q_REAL = (7.3e-4, 3.6e-3, 1e-5, 1e-4)
TRAJ = ['T5', 'T6']
SEEDS = list(range(1200, 1230))
R1_RUNS = ['clear_all4', 'low_all4', 'medium_repeat2', 'medium_pair_wide', 'medium_pair_narrow', 'medium_missing3', 'medium_off']
R0_RUNS = ['medium_repeat2', 'medium_pair_wide', 'medium_pair_narrow', 'medium_missing3']


def job(a):
    traj, run, est, rule, seed = a
    if C._STATE.get('name') != traj:
        C.set_trajectory(traj)
    S.noisy_imu = N.real_noisy_imu
    R.Q_PARAMS = Q_REAL
    R.SIG_PX = 1.0
    r = H.run_one((run, est, seed, rule, 1.0))
    r.update(traj=traj)
    return r


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--smoke', action='store_true')
    a = ap.parse_args()
    jobs = []
    for t in TRAJ:
        for s in SEEDS:
            jobs.append((t, 'medium_repeat2', 'B0', 'R1', s))
            for run in R1_RUNS:
                for e in ('B1', 'B2'):
                    jobs.append((t, run, e, 'R1', s))
            for run in R0_RUNS:
                for e in ('B1', 'B2'):
                    jobs.append((t, run, e, 'R0', s))
    if a.smoke:
        jobs = jobs[:2]
    print('jobs', len(jobs), flush=True)
    with Pool(6) as p:
        res = p.map(job, jobs, chunksize=20)
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / 'h17.json').write_text(json.dumps(res)); print('wrote', len(res))
