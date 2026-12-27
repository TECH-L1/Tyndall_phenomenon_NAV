"""Loaders and generators for the TyndallSim outputs (read-only access to C:/2_sim_for_Tyndall).

Frames: world/body are right-handed (X forward, Y left, Z up); body->world quaternion is xyzw.
Optical frame: x right, y down, z forward. The body origin is the stereo midpoint (the left camera
sits at +B/2 along body Y, the right camera at -B/2).
"""
import json
import math
import pathlib
import sys

import numpy as np

SIM = pathlib.Path('C:/2_sim_for_Tyndall')
sys.path.insert(0, str(SIM / 'scripts'))
from trajectory import state as _ue_state  # noqa: E402  (pure python, left-handed UE convention)

CFG = json.loads((SIM / 'config/experiment.json').read_text())
CAL = json.loads((SIM / 'outputs/sensors/calibration.json').read_text())
FPS = CFG['camera']['fps']
IMU_HZ = CFG['imu_hz']
DT_IMU = 1.0 / IMU_HZ
N_FRAMES = CFG['duration_s'] * FPS
K = np.array(CAL['K'])
BASELINE = CAL['baseline_m']
R_OC_B = np.array(CAL['optical_from_flu_body'], dtype=float)  # FLU body vector -> optical vector
G_W = np.array([0.0, 0.0, -9.80665])
GYRO_BIAS = np.array(CAL['imu_noise_model']['gyro_bias_rad_s'])
ACCEL_BIAS = np.array(CAL['imu_noise_model']['accel_bias_m_s2'])
GYRO_STD = CAL['imu_noise_model']['gyro_white_noise_std_rad_s']
ACCEL_STD = CAL['imu_noise_model']['accel_white_noise_std_m_s2']


def sources():
    """Surveyed sources in the right-handed world: position and unit beam axis (direction of emission)."""
    out = []
    for s in CFG['sources']:
        p = np.array(s['position_m'], dtype=float) * np.array([1, -1, 1])
        d = np.array(s['beam_direction'], dtype=float) * np.array([1, -1, 1])
        out.append(dict(id=s['id'], p=p, d=d / np.linalg.norm(d)))
    return out


def runs():
    return {r['id']: r for r in CFG['runs']}


def quat_xyzw_to_R(q):
    x, y, z, w = q
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def ground_truth():
    """Camera-rate GT: arrays t[N], p[N,3], q[N,4] (xyzw, body->world), v[N,3]."""
    rows = np.loadtxt(SIM / 'outputs/sensors/ground_truth.csv', delimiter=',', skiprows=1)
    t = rows[:, 1] * 1e-9
    p = rows[:, 2:5]
    q = rows[:, 5:9]
    v = np.zeros_like(p)
    for i in range(N_FRAMES):
        _, _, _, _, vx, vy, *_ = _ue_state(i / FPS)
        v[i] = [vx, -vy, 0.0]
    return t, p, q, v


def clean_imu():
    """Noise-free body-frame IMU at 100 Hz from the analytic trajectory (same construction as the sim export)."""
    n = CFG['duration_s'] * IMU_HZ
    gyro = np.zeros((n, 3))
    acc = np.zeros((n, 3))
    for k in range(n):
        t = k / IMU_HZ
        x, y, z, yaw, vx, vy, ax, ay, wy = _ue_state(t)
        c, s = math.cos(yaw), math.sin(yaw)
        Rz = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
        a_ue = Rz.T @ np.array([ax, ay, 9.80665])
        g_ue = np.array([0.0, 0.0, wy])
        gyro[k] = [-g_ue[0], g_ue[1], -g_ue[2]]
        acc[k] = [a_ue[0], -a_ue[1], a_ue[2]]
    return gyro, acc


_CLEAN = None


def noisy_imu(seed):
    """IMU with the sim's constant bias plus white noise, drawn from an independent seed."""
    global _CLEAN
    if _CLEAN is None:
        _CLEAN = clean_imu()
    gyro, acc = _CLEAN
    rng = np.random.default_rng(seed)
    g = gyro + GYRO_BIAS + rng.normal(0, GYRO_STD, gyro.shape)
    a = acc + ACCEL_BIAS + rng.normal(0, ACCEL_STD, acc.shape)
    return g, a


def attitude_error_deg(q_est, q_true):
    """Geodesic angle between two xyzw quaternions in degrees."""
    d = abs(float(np.dot(q_est, q_true)))
    return math.degrees(2 * math.acos(min(1.0, d)))
