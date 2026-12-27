"""Kinematics, GT, synthetic IMU and oracle projection for the trajectories of traj_lib (numpy; right-handed world)."""
import math
import sys

import numpy as np

sys.path.insert(0, 'C:/2_sim_for_Tyndall/scripts')
import traj_lib as TL  # noqa: E402
import simdata as S  # noqa: E402

FPS, IMU_HZ = S.FPS, S.IMU_HZ


def R_of(name, t):
    x, y, z, ro, pi_, ya = TL.pose(name, t)
    return np.array(TL.euler_to_R(ro, pi_, ya)), np.array([x, y, z])


def rot_to_quat_xyzw(R):
    tr = np.trace(R)
    if tr > 0:
        s = math.sqrt(tr + 1) * 2
        q = [(R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s, 0.25 * s]
    elif R[0, 0] > R[1, 1] and R[0, 0] > R[2, 2]:
        s = math.sqrt(1 + R[0, 0] - R[1, 1] - R[2, 2]) * 2
        q = [0.25 * s, (R[0, 1] + R[1, 0]) / s, (R[0, 2] + R[2, 0]) / s, (R[2, 1] - R[1, 2]) / s]
    elif R[1, 1] > R[2, 2]:
        s = math.sqrt(1 + R[1, 1] - R[0, 0] - R[2, 2]) * 2
        q = [(R[0, 1] + R[1, 0]) / s, 0.25 * s, (R[1, 2] + R[2, 1]) / s, (R[0, 2] - R[2, 0]) / s]
    else:
        s = math.sqrt(1 + R[2, 2] - R[0, 0] - R[1, 1]) * 2
        q = [(R[0, 2] + R[2, 0]) / s, (R[1, 2] + R[2, 1]) / s, 0.25 * s, (R[1, 0] - R[0, 1]) / s]
    q = np.array(q)
    return q / np.linalg.norm(q)


def ground_truth(name):
    t = np.arange(S.N_FRAMES) / FPS
    p = np.zeros((S.N_FRAMES, 3)); q = np.zeros((S.N_FRAMES, 4)); v = np.zeros((S.N_FRAMES, 3))
    h = 1e-3
    for i, ti in enumerate(t):
        R, pi_ = R_of(name, ti)
        p[i] = pi_; q[i] = rot_to_quat_xyzw(R)
        v[i] = (R_of(name, ti + h)[1] - R_of(name, ti - h)[1]) / (2 * h)
    return t, p, q, v


def clean_imu(name):
    """Noise-free body-frame gyro and specific force at 100 Hz (central differences of the analytic pose)."""
    n = S.CFG['duration_s'] * IMU_HZ
    gyro = np.zeros((n, 3)); acc = np.zeros((n, 3))
    h = 1e-3
    for k in range(n):
        t = k / IMU_HZ
        R0, p0 = R_of(name, t)
        Rp, pp = R_of(name, t + h); Rm, pm = R_of(name, t - h)
        a_w = (pp - 2 * p0 + pm) / (h * h)
        dR = (Rp - Rm) / (2 * h)
        W = R0.T @ dR   # skew-symmetric body angular velocity
        gyro[k] = [W[2, 1], W[0, 2], W[1, 0]]
        acc[k] = R0.T @ (a_w - S.G_W)
    return gyro, acc


def oracle_projection(name, sources=None):
    """dict (frame, eye, src_idx) -> (u, v, depth) from the true pose; evaluation/diagnostics only."""
    sources = sources or S.sources()
    t, p, q, v = ground_truth(name)
    out = {}
    for i in range(S.N_FRAMES):
        R = S.quat_xyzw_to_R(q[i])
        for eye, off in (('left', np.array([0, +S.BASELINE / 2, 0.0])), ('right', np.array([0, -S.BASELINE / 2, 0.0]))):
            for si, s in enumerate(sources):
                Xc = S.R_OC_B @ (R.T @ (s['p'] - p[i]) - off)
                u = S.K[0, 0] * Xc[0] / Xc[2] + S.K[0, 2]; vv = S.K[1, 1] * Xc[1] / Xc[2] + S.K[1, 2]
                out[(i, eye, si)] = (u, vv, Xc[2])
    return out


def fov_report(name, margin=30):
    """Minimum margin [px] of every source to the image border over the whole trajectory (both eyes), and min depth."""
    orc = oracle_projection(name)
    W, H = S.CAL['image_size']
    worst = 1e9; zmin = 1e9
    for (i, eye, si), (u, vv, z) in orc.items():
        m = min(u, W - u, vv, H - vv)
        worst = min(worst, m); zmin = min(zmin, z)
    return worst, zmin, worst >= margin and zmin > 0.3
