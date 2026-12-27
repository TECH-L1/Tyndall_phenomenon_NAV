"""ESKF extended with survey-error ("map") states, for H12.

For each of n surveyed sources the state holds a position error dX_i (3) and a beam-axis tilt a_i (2, tangent-plane
coordinates around the surveyed axis). Priors are the assumed survey accuracy. Two modes:
  consider : Schmidt-Kalman. The map estimate is never corrected, but its covariance and its correlation with the
             navigation states are kept, so measurements are weighted as if the survey were uncertain.
  estimate : full EKF; the map states are corrected by the measurements as well.
The 15 navigation states and the midpoint propagation are identical to eskf_mid.ESKFMid.
"""
import numpy as np
import eskf as E
import eskf_mid as EM


class ESKFMap(EM.ESKFMid):
    def __init__(self, p, v, q, bg, ba, P0, gyro_nd, accel_nd, gyro_rw, accel_rw, src0, sig_pos, sig_axis_rad, mode):
        super().__init__(p, v, q, bg, ba, P0, gyro_nd, accel_nd, gyro_rw, accel_rw)
        n = len(src0)
        self.n = n
        self.mode = mode
        self.p0 = [s['p'].copy() for s in src0]
        self.d0 = [s['d'].copy() for s in src0]
        self.dp = np.zeros((n, 3))
        self.a = np.zeros((n, 2))
        self.basis = []
        for d in self.d0:
            t = np.array([1.0, 0, 0]) if abs(d[0]) < 0.9 else np.array([0, 1.0, 0])
            e1 = np.cross(d, t); e1 /= np.linalg.norm(e1)
            e2 = np.cross(d, e1)
            self.basis.append((e1, e2))
        N = 15 + 5 * n
        P = np.zeros((N, N))
        P[:15, :15] = self.P
        for i in range(n):
            P[15 + 3 * i:18 + 3 * i, 15 + 3 * i:18 + 3 * i] = np.eye(3) * sig_pos ** 2
            o = 15 + 3 * n + 2 * i
            P[o:o + 2, o:o + 2] = np.eye(2) * sig_axis_rad ** 2
        self.P = P

    # ---- current map estimate
    def src(self, i, a=None, dp=None):
        a = self.a[i] if a is None else a
        dp = self.dp[i] if dp is None else dp
        e1, e2 = self.basis[i]
        d = self.d0[i] + a[0] * e1 + a[1] * e2
        return self.p0[i] + dp, d / np.linalg.norm(d)

    def pos_slice(self, i):
        return slice(15 + 3 * i, 18 + 3 * i)

    def axis_slice(self, i):
        o = 15 + 3 * self.n + 2 * i
        return slice(o, o + 2)

    # ---- propagation (midpoint), covariance carried for the augmented state
    def propagate(self, w_m, a_m, dt):
        w = w_m - self.bg
        a = a_m - self.ba
        q_mid = E.qmul(self.q, E.qexp(w * dt / 2))
        R = E.q2R(q_mid)
        aw = R @ a + E.G_W
        self.p = self.p + self.v * dt + 0.5 * aw * dt * dt
        self.v = self.v + aw * dt
        self.q = E.qmul(self.q, E.qexp(w * dt))
        self.q /= np.linalg.norm(self.q)
        F = np.zeros((15, 15))
        F[0:3, 3:6] = np.eye(3)
        F[3:6, 6:9] = -R @ E.skew(a)
        F[3:6, 12:15] = -R
        F[6:9, 6:9] = -E.skew(w)
        F[6:9, 9:12] = -np.eye(3)
        Phi = np.eye(15) + F * dt + 0.5 * (F * dt) @ (F * dt)
        Gm = np.zeros((15, 12))
        Gm[3:6, 3:6] = R
        Gm[6:9, 0:3] = -np.eye(3)
        Gm[9:12, 6:9] = np.eye(3)
        Gm[12:15, 9:12] = np.eye(3)
        Qc = np.diag([self.sg ** 2] * 3 + [self.sa ** 2] * 3 + [self.sbg ** 2] * 3 + [self.sba ** 2] * 3)
        P = self.P
        P11 = Phi @ P[:15, :15] @ Phi.T + Gm @ Qc @ Gm.T * dt
        P1m = Phi @ P[:15, 15:]
        P[:15, :15] = 0.5 * (P11 + P11.T)
        P[:15, 15:] = P1m
        P[15:, :15] = P1m.T

    def update(self, r, H, Rm, gate=None):
        r = np.atleast_1d(r)
        S = H @ self.P @ H.T + Rm
        nis = float(r @ np.linalg.solve(S, r))
        if gate is not None and nis > gate:
            return False, nis
        K = self.P @ H.T @ np.linalg.inv(S)
        if self.mode == 'consider':
            K[15:, :] = 0.0
        dx = K @ r
        self.p = self.p + dx[0:3]
        self.v = self.v + dx[3:6]
        self.q = E.qmul(self.q, E.qexp(dx[6:9]))
        self.q /= np.linalg.norm(self.q)
        self.bg = self.bg + dx[9:12]
        self.ba = self.ba + dx[12:15]
        if self.mode == 'estimate':
            n = self.n
            self.dp = self.dp + dx[15:15 + 3 * n].reshape(n, 3)
            self.a = self.a + dx[15 + 3 * n:].reshape(n, 2)
        N = self.P.shape[0]
        A = np.eye(N) - K @ H
        P = A @ self.P @ A.T + K @ Rm @ K.T
        Gr = np.eye(N)
        Gr[6:9, 6:9] = np.eye(3) - E.skew(0.5 * dx[6:9])
        P = Gr @ P @ Gr.T
        self.P = 0.5 * (P + P.T)
        return True, nis

    def zupt(self, sigma, gate=None):
        H = np.zeros((3, self.P.shape[0]))
        H[:, 3:6] = np.eye(3)
        return self.update(-self.v, H, np.eye(3) * sigma ** 2, gate)
