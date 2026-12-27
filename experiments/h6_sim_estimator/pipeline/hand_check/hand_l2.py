import sys, math, json
sys.path.insert(0, 'D:/02_research/BRAIN/30_연구/Tyndall phenomenon/experiments/h6_sim_estimator/pipeline')
import numpy as np
import simdata as S
import eskf as E
import run_h6b as R

t, gp, gq, gv = S.ground_truth()
K = S.K; B = S.BASELINE; ROC = S.R_OC_B
cfg = json.load(open('C:/2_sim_for_Tyndall/config/experiment_layout2.json'))
SRC2 = []
for s in cfg['sources']:
    p = np.array(s['position_m'], float) * np.array([1, -1, 1]); d = np.array(s['beam_direction'], float) * np.array([1, -1, 1])
    SRC2.append(dict(id=s['id'], p=p, d=d / np.linalg.norm(d)))


class St: pass


def rows(SRC, i, active, use_beam, sig_px, sig_psi):
    st = St(); st.p = gp[i]; st.q = gq[i]
    Hs, ws = [], []
    nb = 0
    for si in active:
        s = SRC[si]
        for cam in ('left', 'right'):
            pr, H = E.point_pixel(st, s['p'], K, B, ROC, cam)
            Hs.append(H[:, [0, 1, 2, 6, 7, 8]]); ws.append(np.full(2, 1.0 / sig_px ** 2))
            if use_beam:
                th, Hl, ln = E.line_angle(st, s['p'], s['d'], K, B, ROC, cam)
                if ln >= R.MIN_LINE_PX:
                    Hs.append(Hl[:, [0, 1, 2, 6, 7, 8]]); ws.append(np.array([1.0 / sig_psi ** 2])); nb += 1
    return np.vstack(Hs), np.concatenate(ws), nb


def cov(SRC, i, act, beam, sp_, sps):
    Hm, W, nb = rows(SRC, i, act, beam, sp_, sps)
    C = np.linalg.pinv(Hm.T @ (Hm * W[:, None]))
    return math.sqrt(np.trace(C[:3, :3])) * 1000, math.degrees(math.sqrt(np.trace(C[3:, 3:]))), nb


for frame in (0, 200):
    st = St(); st.p = gp[frame]; st.q = gq[frame]
    print('=== L2 frame', frame)
    for si, s in enumerate(SRC2):
        o = []
        for cam in ('left',):
            pr, H = E.point_pixel(st, s['p'], K, B, ROC, cam)
            th, Hl, ln = E.line_angle(st, s['p'], s['d'], K, B, ROC, cam)
            o.append((pr.round(0), round(ln, 1)))
        print(' src', si + 1, 'pix, beam seg px', o)
    for name, act in (('all4', [0, 1, 2, 3]), ('tri', [0, 1, 2]), ('pair_a', [0, 1]), ('pair_b', [2, 3])):
        p1, a1, _ = cov(SRC2, frame, act, False, 0.5, math.radians(1.0))
        p2, a2, nb = cov(SRC2, frame, act, True, 0.5, math.radians(1.0))
        p1w, a1w, _ = cov(SRC2, frame, act, False, 1.0, math.radians(3.0))
        p2w, a2w, _ = cov(SRC2, frame, act, True, 1.0, math.radians(3.0))
        print('  %-7s B1 pos %7.2f mm att %6.3f | B2 pos %7.2f att %6.3f (beam rows %d) ratio att %.2f | filter-weights ratio att %.2f' % (name, p1, a1, p2, a2, nb, a2 / a1, a2w / a1w))
