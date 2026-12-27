"""Post-hoc (not pre-registered): IMU-only dead reckoning (B0 = IMU + initial ZUPT) with measured ADIS16448 noise.

The 4 h, 100 Hz single-axis series from the legacy fog-simulator package replace the sim's constant bias + white noise.
Units (inferred from AVanalysis.m, which generated them: ARW 2.5 deg/sqrt(hr), VRW 0.2 m/s/sqrt(hr)):
gyro in deg/s (std 0.419), accelerometer in g (std 0.0037). Each axis of one 20 s run gets its own non-overlapping
2000-sample block of the series, drawn by seed. Filter settings (Q, P0, ZUPT) are unchanged.
usage: python -I run_imu_realnoise.py --out DIR"""
import argparse, json, pathlib, sys
from multiprocessing import Pool
import numpy as np
import scipy.io as sio
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h7 as H
import simdata as S
import traj_ctx as C

NOISE = pathlib.Path('C:/3_legaacy/26.03.24. 연무환경시뮬레이터데이터전달/26.03.24. 연무환경시뮬레이터데이터전달/MUSim-연무환경/Noise')
TRAJ = ['T1', 'T2', 'T3', 'T4']
SEEDS = list(range(200, 230))  # same seed numbers as H8 (control uses the original noise model with these seeds)
_N = {}


def noise_series():
    if not _N:
        _N['g'] = np.asarray(sio.loadmat(NOISE / 'noise_gyro_4Hr_100Hz.mat')['Noise_gyro']).ravel() * np.pi / 180.0
        _N['a'] = np.asarray(sio.loadmat(NOISE / 'noise_acc_4Hr_100Hz.mat')['Noise_acc']).ravel() * 9.80665
    return _N['g'], _N['a']


def real_noisy_imu(seed):
    """seed here is 1000 + run seed (the call signature of S.noisy_imu); blocks drawn from an independent stream."""
    g_s, a_s = noise_series()
    gyro, acc = S._CLEAN
    n = gyro.shape[0]
    nb = len(g_s) // n
    rng = np.random.default_rng(5000 + seed)
    bg = rng.choice(nb, 3, replace=False); ba = rng.choice(nb, 3, replace=False)
    g = gyro + np.stack([g_s[b * n:(b + 1) * n] for b in bg], axis=1)
    a = acc + np.stack([a_s[b * n:(b + 1) * n] for b in ba], axis=1)
    return g, a


_ORIG = S.noisy_imu


def init(name):
    C.set_trajectory(name)


def job(a):
    traj, model, seed = a
    if C._STATE.get('name') != traj:
        C.set_trajectory(traj)
    S.noisy_imu = real_noisy_imu if model == 'real' else _ORIG
    r = H.run_one(('medium_repeat2', 'B0', seed, 'R1', 1.0))
    r.update(traj=traj, model=model)
    return r


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    g_s, a_s = noise_series()
    print('gyro series rad/s: n', len(g_s), 'mean', g_s.mean(), 'std', g_s.std())
    print('acc series m/s2: n', len(a_s), 'mean', a_s.mean(), 'std', a_s.std())
    jobs = [(t, m, s) for t in TRAJ for m in ('orig', 'real') for s in SEEDS]
    with Pool(6) as p:
        res = p.map(job, jobs, chunksize=10)
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / 'imu_real_noise.json').write_text(json.dumps(res))
    print('wrote', len(res))
