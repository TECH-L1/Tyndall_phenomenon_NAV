"""Post-hoc (not pre-registered), 2026-10-13: which part of the measured ADIS16448 noise drives the inertial-only (B0) error?
B0 (IMU + initial ZUPT), matched Q, medium_repeat2 run (B0 does not use the images), seeds 200-229, T1-T4.
Variants: full (gyro + accel noise), gyro_only (accel noise removed), accel_only (gyro noise removed), none (noise-free IMU: initial errors only).
usage: python -I ablate_b0_noise.py OUT.json"""
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np
import simdata as S
import traj_ctx as C
import run_h6b as R
import run_h7 as H
import run_imu_realnoise as N

R.Q_PARAMS = (7.3e-4, 3.6e-3, 1e-5, 1e-4)
orig = N.real_noisy_imu
mode = {'m': 'full'}


def noisy(seed):
    g, a = orig(seed)
    gc, ac = S._CLEAN
    if mode['m'] == 'gyro_only':
        a = ac.copy()
    elif mode['m'] == 'accel_only':
        g = gc.copy()
    elif mode['m'] == 'none':
        g = gc.copy(); a = ac.copy()
    return g, a


if __name__ == '__main__':
    out = {}
    for traj in ('T1', 'T2', 'T3', 'T4'):
        C.set_trajectory(traj)
        S.noisy_imu = noisy
        for m in ('full', 'gyro_only', 'accel_only', 'none'):
            mode['m'] = m
            res = [H.run_one(('medium_repeat2', 'B0', s, 'R1', 1.0)) for s in range(200, 230)]
            pos = np.array([r['pos_rmse'] for r in res]); att = np.array([r['att_rmse'] for r in res])
            out[f'{traj}_{m}'] = (float(np.median(pos)), float(np.median(att)))
            print(traj, m, 'pos median %.3f m  att median %.3f deg' % (np.median(pos), np.median(att)), flush=True)
    pathlib.Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
