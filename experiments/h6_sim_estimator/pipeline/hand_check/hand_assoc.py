import sys, math, json
sys.path.insert(0, 'D:/02_research/BRAIN/30_연구/Tyndall phenomenon/experiments/h6_sim_estimator/pipeline')
import numpy as np
import simdata as S
import eskf as E
import run_h6b as R

np.set_printoptions(precision=3, suppress=True, linewidth=170)
t, gp, gq, gv = S.ground_truth()
SRC = S.sources(); K = S.K; B = S.BASELINE; ROC = S.R_OC_B
orc = R.oracle()


class St: pass


st = St(); st.p = gp[0]; st.q = gq[0]
P0 = np.diag([R.P0_POS ** 2] * 3 + [R.P0_VEL ** 2] * 3 + [R.P0_ATT ** 2] * 3 + [R.P0_BG ** 2] * 3 + [R.P0_BA ** 2] * 3)
rng = np.random.default_rng(7)
NS = 20000
err = np.zeros((NS, 15))
err[:, 0:3] = rng.normal(0, R.P0_POS, (NS, 3))
err[:, 6:9] = rng.normal(0, R.P0_ATT, (NS, 3))

for run in ('medium_repeat2', 'high_all4'):
    det = R.detections(run)
    print('=====', run, 'frame 0 blobs near each true core (left camera)')
    tot0 = tot1 = totn = 0
    for cam in ('left', 'right'):
        blobs = det[cam][0]
        for si in range(4):
            ou = orc[(0, cam, si)]
            pr, H = E.point_pixel(st, SRC[si]['p'], K, B, ROC, cam)
            Sm = H @ P0 @ H.T + np.eye(2) * R.SIG_PX ** 2
            Si = np.linalg.inv(Sm)
            near = [(b['u'] - ou[0], b['v'] - ou[1], b['peak']) for b in blobs if math.hypot(b['u'] - ou[0], b['v'] - ou[1]) < 60]
            if cam == 'left':
                print('src', si + 1, 'gate radius (isotropic equiv) px', round(math.sqrt(R.GATE_PT * np.sqrt(np.linalg.det(Sm))), 1), 'sigma_pred px (sqrt eig)', np.sqrt(np.linalg.eigvalsh(Sm)).round(1), 'blobs within 60 px (du,dv,peak):', [(round(a, 1), round(b_, 1), round(c, 0)) for a, b_, c in near])
            # Monte Carlo of R0 / R1 choice for this source
            if len(near) < 1: continue
            d_pred = (H @ err.T).T            # (NS,2) predicted pixel error vs truth (pred - true), linearized
            wrong0 = wrong1 = 0; n = 0
            core = None
            cand_all = [(b['u'], b['v'], b['peak']) for b in blobs]
            # identify the true core: nearest blob to oracle
            dd = [math.hypot(u - ou[0], v - ou[1]) for u, v, p in cand_all]
            ic = int(np.argmin(dd))
            for k in range(NS):
                prk = np.array(ou) + d_pred[k]
                best0 = None; cands = []
                for j, (u, v, pk) in enumerate(cand_all):
                    r = np.array([u, v]) - prk
                    nis = float(r @ Si @ r)
                    if nis <= R.GATE_PT:
                        cands.append((nis, j, pk))
                if not cands:
                    continue
                n += 1
                c0 = min(cands)[1]
                pm = max(c[2] for c in cands)
                c1 = min([c for c in cands if c[2] >= 0.5 * pm])[1]
                wrong0 += int(c0 != ic); wrong1 += int(c1 != ic)
            totn += n; tot0 += wrong0; tot1 += wrong1
            if cam == 'left':
                print('   src', si + 1, 'P(wrong choice) R0 %.3f  R1 %.3f  (gated draws %d/%d)' % (wrong0 / max(n, 1), wrong1 / max(n, 1), n, NS))
    print(run, 'overall (src x cam) P(wrong) R0 %.3f R1 %.3f' % (tot0 / max(totn, 1), tot1 / max(totn, 1)))

# steady-state gate radius and center-offset coverage
print('--- steady state gate radius: sqrt(9.21*(sigma_px^2 + sigma_pred^2)), sigma_pred ~ 0.3 px (single-epoch pixel sigma after convergence)')
for sg in (1.0, 2.0, 3.0):
    rad = math.sqrt(R.GATE_PT * (sg ** 2 + 0.3 ** 2))
    print('sigma_px', sg, 'gate radius px', round(rad, 2))
for name, med in (('clear', 0.73), ('low', 0.89), ('medium', 1.62), ('high', 2.61)):
    s_axis = med / 1.1774
    for sg in (1.0, 3.0):
        rad = math.sqrt(R.GATE_PT * (sg ** 2 + 0.09))
        pout = math.exp(-rad ** 2 / (2 * s_axis ** 2))
        print(name, 'median offset', med, 'Rayleigh sigma_axis', round(s_axis, 2), 'sigma_px', sg, 'P(offset > gate) =', '%.4f' % pout)
