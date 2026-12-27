"""Error-state EKF for IMU + stereo-camera measurements of surveyed light sources.

Conventions (match simdata.py):
  world/body right-handed (X fwd, Y left, Z up); q = body->world, xyzw; g_w = (0, 0, -9.80665).
  error state dx = [dp, dv, dtheta, dbg, dba]; dtheta is a body-frame rotation: q_true = q (x) exp(dtheta).
  body origin = stereo midpoint; left camera at +B/2 along body Y, right camera at -B/2.
  optical frame: x right, y down, z forward; X_opt = R_OC_B @ (R^T (X_w - p) - o_cam).
"""
import math

import numpy as np

G_W = np.array([0.0, 0.0, -9.80665])


def skew(a):
    return np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])


def qmul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return np.array([aw * bx + ax * bw + ay * bz - az * by,
                     aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw,
                     aw * bw - ax * bx - ay * by - az * bz])


def qexp(w):
    th = np.linalg.norm(w)
    if th < 1e-12:
        return np.array([0.5 * w[0], 0.5 * w[1], 0.5 * w[2], 1.0]) / np.linalg.norm([0.5 * w[0], 0.5 * w[1], 0.5 * w[2], 1.0])
    k = w / th
    s = math.sin(th / 2)
    return np.array([k[0] * s, k[1] * s, k[2] * s, math.cos(th / 2)])


def q2R(q):
    x, y, z, w = q
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


class ESKF:
    def __init__(self, p, v, q, bg, ba, P0, gyro_nd, accel_nd, gyro_rw, accel_rw):
        self.p, self.v, self.q = np.array(p, float), np.array(v, float), np.array(q, float)
        self.bg, self.ba = np.array(bg, float), np.array(ba, float)
        self.P = np.array(P0, float)
        self.sg, self.sa, self.sbg, self.sba = gyro_nd, accel_nd, gyro_rw, accel_rw

    def propagate(self, w_m, a_m, dt):
        R = q2R(self.q)
        w = w_m - self.bg
        a = a_m - self.ba
        aw = R @ a + G_W
        self.p = self.p + self.v * dt + 0.5 * aw * dt * dt
        self.v = self.v + aw * dt
        self.q = qmul(self.q, qexp(w * dt))
        self.q /= np.linalg.norm(self.q)
        F = np.zeros((15, 15))
        F[0:3, 3:6] = np.eye(3)
        F[3:6, 6:9] = -R @ skew(a)
        F[3:6, 12:15] = -R
        F[6:9, 6:9] = -skew(w)
        F[6:9, 9:12] = -np.eye(3)
        Phi = np.eye(15) + F * dt + 0.5 * (F * dt) @ (F * dt)
        Gm = np.zeros((15, 12))
        Gm[3:6, 3:6] = R        # accel white noise -> velocity
        Gm[6:9, 0:3] = -np.eye(3)  # gyro white noise -> angle
        Gm[9:12, 6:9] = np.eye(3)   # gyro bias walk
        Gm[12:15, 9:12] = np.eye(3)  # accel bias walk
        Qc = np.diag([self.sg ** 2] * 3 + [self.sa ** 2] * 3 + [self.sbg ** 2] * 3 + [self.sba ** 2] * 3)
        self.P = Phi @ self.P @ Phi.T + Gm @ Qc @ Gm.T * dt
        self.P = 0.5 * (self.P + self.P.T)

    def update(self, r, H, Rm, gate=None):
        """r: residual (measured - predicted), H: (m,15), Rm: (m,m). Returns (accepted, nis)."""
        r = np.atleast_1d(r)
        S = H @ self.P @ H.T + Rm
        nis = float(r @ np.linalg.solve(S, r))
        if gate is not None and nis > gate:
            return False, nis
        K = self.P @ H.T @ np.linalg.inv(S)
        dx = K @ r
        self.p = self.p + dx[0:3]
        self.v = self.v + dx[3:6]
        self.q = qmul(self.q, qexp(dx[6:9]))
        self.q /= np.linalg.norm(self.q)
        self.bg = self.bg + dx[9:12]
        self.ba = self.ba + dx[12:15]
        I = np.eye(15)
        A = I - K @ H
        self.P = A @ self.P @ A.T + K @ Rm @ K.T
        Gr = np.eye(15)
        Gr[6:9, 6:9] = np.eye(3) - skew(0.5 * dx[6:9])
        self.P = Gr @ self.P @ Gr.T
        self.P = 0.5 * (self.P + self.P.T)
        return True, nis

    def zupt(self, sigma, gate=None):
        H = np.zeros((3, 15))
        H[:, 3:6] = np.eye(3)
        return self.update(-self.v, H, np.eye(3) * sigma ** 2, gate)


def _cam_offset(cam, baseline):
    return np.array([0.0, +0.5 * baseline, 0.0]) if cam == 'left' else np.array([0.0, -0.5 * baseline, 0.0])


def _project(p, q, X_w, K, baseline, R_oc_b, cam):
    R = q2R(q)
    Xb = R.T @ (X_w - p)
    Xc = R_oc_b @ (Xb - _cam_offset(cam, baseline))
    pix = np.array([K[0, 0] * Xc[0] / Xc[2] + K[0, 2], K[1, 1] * Xc[1] / Xc[2] + K[1, 2]])
    return pix, Xc, Xb, R


def _dpix_dX(K, Xc):
    x, y, z = Xc
    return np.array([[K[0, 0] / z, 0, -K[0, 0] * x / z ** 2], [0, K[1, 1] / z, -K[1, 1] * y / z ** 2]])


def _dXc_dstate(R, Xb, R_oc_b):
    """Jacobian of the optical-frame point wrt [dp (3), dtheta (3)] in the 15-state layout."""
    J = np.zeros((3, 15))
    J[:, 0:3] = -R_oc_b @ R.T
    J[:, 6:9] = R_oc_b @ skew(Xb)
    return J


def point_pixel(st, X_w, K, baseline, R_oc_b, cam):
    """Predicted pixel (2,) and Jacobian (2,15) for a surveyed 3D point."""
    pix, Xc, Xb, R = _project(st.p, st.q, X_w, K, baseline, R_oc_b, cam)
    return pix, _dpix_dX(K, Xc) @ _dXc_dstate(R, Xb, R_oc_b)


def line_angle(st, X_w, d_w, K, baseline, R_oc_b, cam, s=1.0):
    """Predicted image-plane direction angle atan2(dv, du) of the 3D ray X_w + s*d_w (s>0), its Jacobian
    (1,15) wrt the state, and the projected segment length in px (quality gate)."""
    p1, Xc1, Xb1, R = _project(st.p, st.q, X_w, K, baseline, R_oc_b, cam)
    p2, Xc2, Xb2, _ = _project(st.p, st.q, X_w + s * d_w, K, baseline, R_oc_b, cam)
    du, dv = p2 - p1
    n2 = du * du + dv * dv
    theta = math.atan2(dv, du)
    J1 = _dpix_dX(K, Xc1) @ _dXc_dstate(R, Xb1, R_oc_b)
    # X2 = X_w + s d moves with the same dp, and Xb2 = R^T (X2 - p)
    J2 = _dpix_dX(K, Xc2) @ _dXc_dstate(R, Xb2, R_oc_b)
    dPix = J2 - J1  # (2,15)
    Hrow = (du * dPix[1] - dv * dPix[0]) / max(n2, 1e-12)
    return theta, Hrow[None, :], math.sqrt(n2)


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi
