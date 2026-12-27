"""Post-hoc (not pre-registered): B0/B1/B2 (rule R1) with measured ADIS16448 noise versus the original noise model.
Same blocks, units and filter settings as run_imu_realnoise.py. usage: python -I run_imu_realnoise_est.py --out DIR"""
import argparse, json, pathlib, sys
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h7 as H
import simdata as S
import traj_ctx as C
import run_imu_realnoise as N

TRAJ = ['T1', 'T2', 'T3', 'T4']
RUNS = ['clear_all4', 'low_all4', 'medium_repeat2', 'medium_pair_wide', 'medium_pair_narrow']
SEEDS = list(range(200, 230))


def job(a):
    traj, model, run, est, seed = a
    if C._STATE.get('name') != traj:
        C.set_trajectory(traj)
    S.noisy_imu = N.real_noisy_imu if model == 'real' else N._ORIG
    r = H.run_one((run, est, seed, 'R1', 1.0))
    r.update(traj=traj, model=model)
    return r


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); a = ap.parse_args()
    jobs = [(t, m, run, e, s) for t in TRAJ for m in ('orig', 'real') for run in RUNS for e in ('B0', 'B1', 'B2')
            for s in SEEDS if not (e == 'B0' and run != 'medium_repeat2')]
    with Pool(6) as p:
        res = p.map(job, jobs, chunksize=20)
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / 'imu_real_noise_est.json').write_text(json.dumps(res))
    print('wrote', len(res))
