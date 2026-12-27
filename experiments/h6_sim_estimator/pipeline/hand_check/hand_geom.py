import sys, math, json
sys.path.insert(0, 'D:/02_research/BRAIN/30_연구/Tyndall phenomenon/experiments/h6_sim_estimator/pipeline')
import numpy as np
import simdata as S
import eskf as E
import run_h6b as R

t, gp, gq, gv = S.ground_truth()
print('T1 pose frame0', gp[0], gq[0], 'frame 100', gp[100], 'frame 200', gp[200], gp[300])
np.set_printoptions(precision=4, suppress=True, linewidth=160)
SRC = S.SRC if hasattr(S, 'SRC') else S.sources()
K = S.K; B = S.BASELINE; ROC = S.R_OC_B


class St:
    pass


def pose_state(i):
    st = St(); st.p = gp[i]; st.q = gq[i]; return st


def pix_all(i):
    st = pose_state(i)
    out = {}
    for si, s in enumerate(SRC):
        for cam in ('left', 'right'):
            pr, H, Xc = None, None, None
            pr, H = E.point_pixel(st, s['p'], K, B, ROC, cam)
            _, Xc, _, _ = E._project(st.p, st.q, s['p'], K, B, ROC, cam)
            th, Hl, ln = E.line_angle(st, s['p'], s['d'], K, B, ROC, cam)
            out[(si, cam)] = (pr, Xc, H, th, Hl, ln)
    return out


for i in (0, 200):
    print('--- frame', i)
    o = pix_all(i)
    for (si, cam), (pr, Xc, H, th, Hl, ln) in o.items():
        if cam == 'left':
            print('src', si + 1, 'pix', pr, 'depth Z', round(Xc[2], 3), 'beam angle deg', round(math.degrees(th), 1), 'seg px', round(ln, 1))
