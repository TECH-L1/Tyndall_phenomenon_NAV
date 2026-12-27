"""Rank / weak-mode analysis of the point information matrix (single epoch, frame 0 and 200) for the current layout and layout L2.
Shows that two sources leave one pose direction unobserved by points (rotation of the camera about the line through the two
sources) and how much information the beam rows add along it. Read-only, no new simulation."""
import sys, math, json
sys.path.insert(0, 'D:/02_research/BRAIN/30_연구/Tyndall phenomenon/experiments/h6_sim_estimator/pipeline')
import numpy as np
import simdata as S
import eskf as E
import run_h6b as R

np.set_printoptions(precision=3, suppress=True, linewidth=170)
t, gp, gq, gv = S.ground_truth()
K = S.K; B = S.BASELINE; ROC = S.R_OC_B
IDX = [0, 1, 2, 6, 7, 8]
cfg2 = json.load(open('C:/2_sim_for_Tyndall/config/experiment_layout2.json'))
SRC2 = []
for s in cfg2['sources']:
    p = np.array(s['position_m'], float) * np.array([1, -1, 1]); d = np.array(s['beam_direction'], float) * np.array([1, -1, 1])
    SRC2.append(dict(p=p, d=d / np.linalg.norm(d)))
SRC1 = S.sources()


class St: pass


def rows(SRC, st, active, beam, sp=0.5, sb=math.radians(1.0)):
    Hs, ws = [], []
    for si in active:
        for cam in ('left', 'right'):
            pr, H = E.point_pixel(st, SRC[si]['p'], K, B, ROC, cam)
            Hs.append(H[:, IDX]); ws.append(np.full(2, 1 / sp ** 2))
            if beam:
                th, Hl, ln = E.line_angle(st, SRC[si]['p'], SRC[si]['d'], K, B, ROC, cam)
                if ln >= R.MIN_LINE_PX:
                    Hs.append(Hl[:, IDX]); ws.append(np.array([1 / sb ** 2]))
    return np.vstack(Hs), np.concatenate(ws)


D = np.diag([100.0] * 3 + [180 / math.pi] * 3)     # state units: cm, deg
Di = np.linalg.inv(D)
names = ['px', 'py', 'pz', 'ax', 'ay', 'az']
for tag, SRC, sets in (('current layout', SRC1, {'all4': [0, 1, 2, 3], 'missing3(1,2,4)': [0, 1, 3], 'pair_wide(1,4)': [0, 3], 'pair_narrow(1,2)': [0, 1]}),
                       ('layout L2', SRC2, {'all4': [0, 1, 2, 3], 'tri(1,2,3)': [0, 1, 2], 'pair_a(1,2)': [0, 1], 'pair_b(3,4)': [2, 3]})):
    for fr in (0, 200):
        st = St(); st.p = gp[fr]; st.q = gq[fr]
        print('=====', tag, 'frame', fr)
        for label, act in sets.items():
            Hp, Wp = rows(SRC, st, act, False); Hb, Wb = rows(SRC, st, act, True)
            Ip = Di.T @ (Hp.T @ (Hp * Wp[:, None])) @ Di; Ib = Di.T @ (Hb.T @ (Hb * Wb[:, None])) @ Di
            w, V = np.linalg.eigh(Ip)
            rank = int((w > 1e-6 * w[-1]).sum())
            v = V[:, 0]
            wb = float(v @ Ib @ v)
            wbmin = np.linalg.eigvalsh(Ib)[0]
            print('%-18s rank(points)=%d  smallest eig points %.3g -> weakest-mode info with beams %.3g | smallest eig of beams-included %.3g | weak vec %s' % (
                label, rank, w[0], wb, wbmin, dict(zip(names, np.round(v, 2)))))
