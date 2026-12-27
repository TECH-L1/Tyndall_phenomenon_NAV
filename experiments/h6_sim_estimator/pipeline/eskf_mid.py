"""ESKF with midpoint-attitude strapdown (H8). Only propagate() differs from eskf.ESKF: the specific force is rotated with
the attitude at the middle of the step, which removes the first-order integration bias on rotating trajectories."""
import numpy as np
import eskf as E


class ESKFMid(E.ESKF):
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
        self.P = Phi @ self.P @ Phi.T + Gm @ Qc @ Gm.T * dt
        self.P = 0.5 * (self.P + self.P.T)
