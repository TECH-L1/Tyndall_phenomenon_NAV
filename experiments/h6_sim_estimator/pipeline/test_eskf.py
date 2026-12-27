"""Self-checks for eskf.py (run: python -I test_eskf.py). Prints numbers; exits non-zero on failure."""
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import eskf as E  # noqa: E402
import simdata as S  # noqa: E402

rng = np.random.default_rng(1)
fails = []


def state_with(p, q):
    return E.ESKF(p, np.zeros(3), q, np.zeros(3), np.zeros(3), np.eye(15), 1e-4, 2e-3, 1e-5, 1e-4)


def perturbed(st, dx):
    s2 = state_with(st.p + dx[0:3], E.qmul(st.q, E.qexp(dx[6:9])))
    return s2


def rand_state():
    q = rng.normal(size=4)
    q /= np.linalg.norm(q)
    # keep the camera looking roughly toward +X so points are in front
    q = E.qmul(E.qexp(rng.normal(scale=0.2, size=3)), np.array([0, 0, 0, 1.0]))
    return state_with(rng.normal(scale=0.2, size=3), q)


# 1. numeric Jacobians (point pixel and line angle), both cameras
worst_pt, worst_ln = 0.0, 0.0
for trial in range(200):
    st = rand_state()
    X = np.array([2.0, 0, 1.0]) + rng.normal(scale=0.5, size=3)
    d = rng.normal(size=3)
    d /= np.linalg.norm(d)
    for cam in ('left', 'right'):
        pix, H = E.point_pixel(st, X, S.K, S.BASELINE, S.R_OC_B, cam)
        th, Hl, L = E.line_angle(st, X, d, S.K, S.BASELINE, S.R_OC_B, cam)
        eps = 1e-6
        Hn = np.zeros((2, 15))
        Hln = np.zeros((1, 15))
        for j in (0, 1, 2, 6, 7, 8):
            dx = np.zeros(15)
            dx[j] = eps
            s2 = perturbed(st, dx)
            pix2, _ = E.point_pixel(s2, X, S.K, S.BASELINE, S.R_OC_B, cam)
            th2, _, _ = E.line_angle(s2, X, d, S.K, S.BASELINE, S.R_OC_B, cam)
            Hn[:, j] = (pix2 - pix) / eps
            Hln[0, j] = E.wrap(th2 - th) / eps
        worst_pt = max(worst_pt, np.abs(Hn - H).max() / (np.abs(H).max() + 1e-9))
        worst_ln = max(worst_ln, np.abs(Hln - Hl).max() / (np.abs(Hl).max() + 1e-9))
print(f'jacobian worst relative error: point={worst_pt:.2e} line={worst_ln:.2e}')
if worst_pt > 1e-4 or worst_ln > 1e-4:
    fails.append('jacobian')

# 2. noise-free strapdown reproduces the GT trajectory
t, p, q, v = S.ground_truth()
g, a = S.clean_imu()
st = E.ESKF(p[0], v[0], q[0], np.zeros(3), np.zeros(3), np.eye(15) * 1e-6, 0, 0, 0, 0)
for k in range(1995):
    st.propagate(g[k], a[k], 0.01)
i = 399  # t = 19.95
perr = np.linalg.norm(st.p - p[i])
aerr = S.attitude_error_deg(st.q, q[i])
print(f'strapdown (noise-free) at t=19.95 s: pos err={perr:.4f} m, att err={aerr:.4f} deg')
if perr > 0.02 or aerr > 0.05:
    fails.append('strapdown')

# 3. update algebra: a perfect point measurement of a perturbed state removes the pixel residual
st = rand_state()
X = np.array([2.0, 0.1, 1.0])
truth = state_with(st.p + np.array([0.02, -0.01, 0.015]), E.qmul(st.q, E.qexp([0.004, -0.003, 0.002])))
st.P = np.diag([0.05 ** 2] * 3 + [1e-4] * 3 + [0.02 ** 2] * 3 + [1e-6] * 6)
for _ in range(5):
    for cam in ('left', 'right'):
        z, _ = E.point_pixel(truth, X, S.K, S.BASELINE, S.R_OC_B, cam)
        pr, H = E.point_pixel(st, X, S.K, S.BASELINE, S.R_OC_B, cam)
        st.update(z - pr, H, np.eye(2) * 0.25)
z, _ = E.point_pixel(truth, X, S.K, S.BASELINE, S.R_OC_B, 'left')
pr, _ = E.point_pixel(st, X, S.K, S.BASELINE, S.R_OC_B, 'left')
print(f'pixel residual after repeated updates: {np.linalg.norm(z - pr):.4f} px; P symmetric: {np.allclose(st.P, st.P.T)}; min eig: {np.linalg.eigvalsh(st.P).min():.2e}')
if np.linalg.norm(z - pr) > 0.1 or np.linalg.eigvalsh(st.P).min() < -1e-12:
    fails.append('update')

print('FAIL: ' + ', '.join(fails) if fails else 'ALL CHECKS PASSED')
sys.exit(1 if fails else 0)
