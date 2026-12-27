"""H15R runner: measured ADIS16448 IMU noise with the filter process noise matched to it, then the H15 sigma_px sweep.
Part A (seeds 200-229, sigma_px 1 px, rule R1; R0 for the medium cells): old Q vs matched Q under measured noise.
Part B (seeds 900-929, matched Q): sigma_px 1, 2, 3 px in low, medium (4 and 2 sources) and high fog, as in H15.
usage: python -I run_h15r.py --out DIR [--smoke]"""
import argparse, json, pathlib, sys
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h7 as H
import run_h6b as R
import simdata as S
import traj_ctx as C
import run_imu_realnoise as N

TRAJ = ['T1', 'T2', 'T3', 'T4']
Q_OLD = tuple(R.Q_PARAMS)               # (1e-4, 2e-3, 1e-5, 1e-4)
Q_REAL = (7.3e-4, 3.6e-3, 1e-5, 1e-4)   # white-noise densities = per-sample std * sqrt(0.01 s): 7.31e-3 -> 7.3e-4 rad/s/sqrt(Hz), 0.0363 -> 3.6e-3 m/s2/sqrt(Hz); random walks unchanged
A_RUNS = ['clear_all4', 'low_all4', 'medium_repeat2', 'medium_pair_wide', 'medium_pair_narrow', 'medium_missing3']
A_MED = ['medium_repeat2', 'medium_pair_wide', 'medium_pair_narrow', 'medium_missing3']
B_RUNS = ['low_all4', 'medium_repeat2', 'medium_pair_narrow', 'high_all4']
SEEDS_A = list(range(200, 230)); SEEDS_B = list(range(900, 930))


def job(a):
    part, traj, run, est, sig, seed, qmode, rule = a
    if C._STATE.get('name') != traj:
        C.set_trajectory(traj)
    S.noisy_imu = N.real_noisy_imu
    R.Q_PARAMS = Q_REAL if qmode == 'matched' else Q_OLD
    R.SIG_PX = sig
    r = H.run_one((run, est, seed, rule, 1.0))
    r.update(part=part, traj=traj, sig=sig, qmode=qmode)
    return r


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--smoke', action='store_true')
    a = ap.parse_args()
    jobs = []
    for t in TRAJ:
        for q in ('old', 'matched'):
            for s in SEEDS_A:
                jobs.append(('A', t, 'medium_repeat2', 'B0', 1.0, s, q, 'R1'))
                for run in A_RUNS:
                    for e in ('B1', 'B2'):
                        jobs.append(('A', t, run, e, 1.0, s, q, 'R1'))
        for s in SEEDS_A:
            for run in A_MED:
                for e in ('B1', 'B2'):
                    jobs.append(('A', t, run, e, 1.0, s, 'matched', 'R0'))
        for s in SEEDS_B:
            jobs.append(('B', t, 'medium_repeat2', 'B0', 1.0, s, 'matched', 'R1'))
            for run in B_RUNS:
                for e in ('B1', 'B2'):
                    for sg in (1.0, 2.0, 3.0):
                        jobs.append(('B', t, run, e, sg, s, 'matched', 'R1'))
    if a.smoke:
        jobs = jobs[:2]
    print('jobs', len(jobs), flush=True)
    with Pool(6) as p:
        res = p.map(job, jobs, chunksize=30)
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / 'h15r.json').write_text(json.dumps(res))
    print('wrote', len(res))
