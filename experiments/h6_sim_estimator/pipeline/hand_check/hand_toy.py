"""Small closed-form numbers used in the hand-derivation page: 2-state (lateral position, yaw) Kalman toy, process-noise growth,
fog-level hand predictions from the 5.4 coefficients, depth formulas, and the exact wrong-association formula arithmetic."""
import sys, math, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
import numpy as np
import simdata as S
import eskf as E
from math import erf, sqrt

t, gp, gq, gv = S.ground_truth()


class St: pass


st = St(); st.p = gp[0]; st.q = gq[0]
print('=== 2-state toy (lateral y, yaw), u-row of the left camera, sigma_px 1')
def H1(si):
    pr, H = E.point_pixel(st, S.sources()[si]['p'], S.K, S.BASELINE, S.R_OC_B, 'left')
    return np.array([H[0, 1], H[0, 8] * math.pi / 180])
P = np.diag([0.05 ** 2, 1.0])
print('H per source (px/m, px/deg):', [H1(i).round(2).tolist() for i in range(4)])
for order in ([0], [0, 1], [0, 1, 2, 3]):
    Pk = P.copy()
    for si in order:
        h = H1(si)[None, :]; Sm = h @ Pk @ h.T + 1.0; K = Pk @ h.T / Sm
        if si == order[0] and len(order) == 1:
            print('first point: S', Sm.ravel(), 'PH^T', (P @ h.T).ravel(), 'K', K.ravel())
        Pk = Pk - K @ h @ Pk
    sg = np.sqrt(np.diag(Pk))
    print('sources', [o + 1 for o in order], 'P+', Pk.tolist(), 'sigma (m, deg)', sg, 'corr %.3f' % (Pk[0, 1] / (sg[0] * sg[1])))
h = H1(0)[None, :]; Sm = (h @ P @ h.T + 1.0)[0, 0]; K = (P @ h.T / Sm).ravel()
print('residual 5.86 px ->', K * 5.86)

print('=== 1D yaw toy')
Hd = 320 * math.pi / 180
S1 = Hd ** 2 + 1; K1 = Hd / S1
print('H', Hd, 'S', S1, 'K', K1, 'sigma+', math.sqrt(1 - K1 * Hd), 'after 8:', 1 / math.sqrt(1 + 8 * Hd ** 2))

print('=== process noise growth')
q = 3.6e-3; N = 7.3e-4; g = 9.80665
for tt in (5, 10, 15):
    print(tt, 'sv %.4f sp %.3f theta %.3f deg tilt->pos %.3f' % (q * math.sqrt(tt), q * math.sqrt(tt ** 3 / 3), math.degrees(N * math.sqrt(tt)), g * N * tt ** 2.5 / math.sqrt(20)))
print('legacy Q tilt->pos 15 s', g * 1e-4 * 15 ** 2.5 / math.sqrt(20))
Pm = np.diag([2.5e-3, 1e-4]); Phi = np.array([[1, 0.01], [0, 1]]); Qd = np.diag([0, q * q * 0.01])
print('P+ (p,v) one step', (Phi @ Pm @ Phi.T + Qd).tolist())

print('=== fog hand predictions (coefficients 16.4 mm/px, 0.50 deg/px from 8.19 mm / 0.250 deg at 0.5 px)')
kp, ka = 8.19 / 0.5, 0.250 / 0.5
for name, rms, sim in (('clear', 1.13, (5.5, 0.222)), ('low', 1.40, (12.1, 0.535)), ('medium', 2.27, (23.2, 0.943)), ('high', 3.86, (68, 2.699))):
    sd = math.sqrt((rms / math.sqrt(2)) ** 2 + 0.5 ** 2)
    print(name, 'sigma_det %.2f hand pos %.1f mm att %.2f deg | sim %s | sim/hand att %.2f' % (sd, kp * sd, ka * sd, sim, sim[1] / (ka * sd)))

print('=== depth formulas')
f, B = 320.0, 0.075
print('z=fL/s: L=0.9, s=177.3 ->', f * 0.9 / 177.3, 'sigma_z', 1.62 * 0.7071 / 177.3)
print('stereo z=1.5: d', f * B / 1.5, 'sigma_z', 1.5 ** 2 / (f * B) * 0.7071)
print('lateral px->m at z 1.5, 3.0:', 1.5 / f, 3.0 / f)

print('=== gate and Rayleigh')
for sg in (1, 2, 3):
    print('sigma_px', sg, 'gate radius', math.sqrt(9.21 * (sg ** 2 + 0.09)))
for name, med in (('clear', 0.73), ('low', 0.89), ('medium', 1.62), ('high', 2.61)):
    so = med / 1.1774
    print(name, 'sigma_off %.2f' % so, 'P(out) sigma_px 1: %.4f' % math.exp(-(9.21 * 1.09) / (2 * so ** 2)), 'sigma_px 3: %.5f' % math.exp(-(9.21 * 9.09) / (2 * so ** 2)))
print('exercise 5: 1-Phi(14/24) =', 1 - 0.5 * (1 + erf(14 / 24 / sqrt(2))))
