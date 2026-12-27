"""Extra numbers for the hand-derivation learning page (2026-10-13): beam-angle Jacobian per source, exact (Mahalanobis)
wrong-association probability, and the weak mode of the point information matrix with the beam's contribution along it.
Read-only on the simulator outputs; no new simulation."""
import sys, math, json
sys.path.insert(0, 'D:/02_research/BRAIN/30_연구/Tyndall phenomenon/experiments/h6_sim_estimator/pipeline')
import numpy as np
import simdata as S
import eskf as E
import run_h6b as R

np.set_printoptions(precision=4, suppress=True, linewidth=170)
t, gp, gq, gv = S.ground_truth()
SRC = S.sources(); K = S.K; B = S.BASELINE; ROC = S.R_OC_B


class St: pass


st = St(); st.p = gp[0]; st.q = gq[0]
IDX = [0, 1, 2, 6, 7, 8]   # dp (body x,y,z), dtheta (body x,y,z)

print('=== 1. beam-angle Jacobian d(psi)/d[dp, dtheta] per source, left camera, frame 0 (deg per mm, deg per deg)')
for si, s in enumerate(SRC):
    th, Hl, ln = E.line_angle(st, s['p'], s['d'], K, B, ROC, 'left')
    h = Hl[0][IDX]
    pos_deg_per_mm = np.degrees(h[:3]) * 1e-3
    att_deg_per_deg = h[3:]
    print('src', si + 1, 'psi %.1f deg seg %.1f px' % (math.degrees(th), ln), '| dpsi per mm body (x,y,z) [deg/mm]:', pos_deg_per_mm, '| dpsi per deg of dtheta (x,y,z) [deg/deg]:', att_deg_per_deg)

print('=== 2. wrong-association probability, exact Mahalanobis form P = 1 - Phi( 0.5*sqrt(d^T S^-1 d) )')
from math import erf, sqrt
Phi = lambda x: 0.5 * (1 + erf(x / sqrt(2)))
P0 = np.diag([R.P0_POS ** 2] * 3 + [R.P0_VEL ** 2] * 3 + [R.P0_ATT ** 2] * 3 + [R.P0_BG ** 2] * 3 + [R.P0_BA ** 2] * 3)
for si, blobs_d in ((0, [(4.9, 12.1), (7.2, 18.0)]),):
    pr, H = E.point_pixel(st, SRC[si]['p'], K, B, ROC, 'left')
    Sm = H @ P0 @ H.T + np.eye(2) * R.SIG_PX ** 2
    print('src', si + 1, 'S (px^2) =', Sm.tolist(), 'sqrt eig', np.sqrt(np.linalg.eigvalsh(Sm)))
    for d in blobs_d:
        d = np.array(d); m = float(np.sqrt(d @ np.linalg.solve(Sm, d)))
        euc = 1 - Phi(np.linalg.norm(d) / (2 * np.sqrt(np.trace(Sm) / 2)))
        print('  d', d, 'Mahalanobis |d|_S = %.3f -> P = %.3f ; Euclid approx %.3f' % (m, 1 - Phi(m / 2), euc))

print('=== 3. weak mode of point information (position in m, attitude in rad), frame 0, sigma_px 0.5, beam sigma 1 deg')
def rows(active, beam):
    Hs, ws = [], []
    for si in active:
        for cam in ('left', 'right'):
            pr, H = E.point_pixel(st, SRC[si]['p'], K, B, ROC, cam)
            Hs.append(H[:, IDX]); ws.append(np.full(2, 1 / 0.5 ** 2))
            if beam:
                th, Hl, ln = E.line_angle(st, SRC[si]['p'], SRC[si]['d'], K, B, ROC, cam)
                if ln >= R.MIN_LINE_PX:
                    Hs.append(Hl[:, IDX]); ws.append(np.array([1 / math.radians(1.0) ** 2]))
    return np.vstack(Hs), np.concatenate(ws)
names = ['px', 'py', 'pz', 'ax', 'ay', 'az']
for label, act in (('all4', [0, 1, 2, 3]), ('pair_wide(1,4)', [0, 3]), ('pair_narrow(1,2)', [0, 1])):
    Hp, Wp = rows(act, False); Hb, Wb = rows(act, True)
    Ip = Hp.T @ (Hp * Wp[:, None]); Ib = Hb.T @ (Hb * Wb[:, None])
    # scale: position 1 cm and attitude 1 deg are the natural units
    Dsc = np.diag([100.0] * 3 + [180 / math.pi / 1.0] * 3)  # state in (cm, deg)
    Ipn = np.linalg.inv(Dsc).T @ Ip @ np.linalg.inv(Dsc); Ibn = np.linalg.inv(Dsc).T @ Ib @ np.linalg.inv(Dsc)
    w, V = np.linalg.eigh(Ipn)
    v = V[:, 0]
    wb = float(v @ Ibn @ v)
    print(label, 'point-only info eigenvalues (per cm^2/deg^2):', w)
    print('   weakest mode vector (cm,cm,cm,deg,deg,deg):', dict(zip(names, np.round(v, 3))), ' info along it: points %.3g -> with beams %.3g (x%.1f)' % (w[0], wb, wb / w[0]))
    print('   weak-mode sigma: points-only %.3g (cm|deg units) -> with beams %.3g' % (1 / math.sqrt(w[0]), 1 / math.sqrt(wb)))
