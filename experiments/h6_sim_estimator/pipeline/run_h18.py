"""H18 runner: layout L2 (beams screened offline for usable projection and no overlap), trajectories T1-T4, measured IMU noise, matched Q,
sigma_px 1 px, rule R1, seeds 1300-1329. Runs: L2_clear_all4, L2_low_all4, L2_medium_all4 (B0, B1, B2), L2_medium_tri, L2_medium_pair_a, L2_medium_pair_b, L2_medium_off.
usage: python -I run_h18.py --out DIR [--smoke]"""
import argparse, json, pathlib, sys
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h7 as H
import run_h6b as R
import simdata as S
import traj_ctx as C
import layout_ctx as LC
import run_imu_realnoise as N

Q_REAL = (7.3e-4, 3.6e-3, 1e-5, 1e-4)
TRAJ = ['T1', 'T2', 'T3', 'T4']
SEEDS = list(range(1300, 1330))
RUNS = ['L2_clear_all4', 'L2_low_all4', 'L2_medium_all4', 'L2_medium_tri', 'L2_medium_pair_a', 'L2_medium_pair_b', 'L2_medium_off']
_LAYOUT_SET = []


def job(a):
    traj, run, est, seed = a
    if not _LAYOUT_SET:
        LC.set_layout(); _LAYOUT_SET.append(1)
    if C._STATE.get('name') != traj:
        LC.set_traj(traj)
    S.noisy_imu = N.real_noisy_imu
    R.Q_PARAMS = Q_REAL
    R.SIG_PX = 1.0
    r = H.run_one((run, est, seed, 'R1', 1.0))
    r.update(traj=traj)
    return r


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--smoke', action='store_true')
    a = ap.parse_args()
    jobs = []
    for t in TRAJ:
        for s in SEEDS:
            jobs.append((t, 'L2_medium_all4', 'B0', s))
            for run in RUNS:
                for e in ('B1', 'B2'):
                    jobs.append((t, run, e, s))
    if a.smoke:
        jobs = jobs[:2]
    print('jobs', len(jobs), flush=True)
    with Pool(6) as p:
        res = p.map(job, jobs, chunksize=20)
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / 'h18.json').write_text(json.dumps(res)); print('wrote', len(res))
