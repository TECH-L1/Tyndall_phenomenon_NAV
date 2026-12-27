"""H20: analytic Jacobian of the endpoint-to-line residual vs the numerical one in hand_line_oof."""
import sys, math
sys.path.insert(0, 'D:/02_research/BRAIN/30_연구/Tyndall phenomenon/experiments/h6_sim_estimator/pipeline')
sys.path.insert(0, 'D:/02_research/BRAIN/30_연구/Tyndall phenomenon/experiments/h6_sim_estimator/pipeline/hand_check')
import numpy as np
import hand_line_oof as L


def sk(a):
    return np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])


def analytic(p, R, s, cam, ends):
    Xb = R.T @ (s['p'] - p); db = R.T @ s['d']               # body-frame, before the lens offset
    X = L.ROC @ (Xb - L.cam_off(cam)); dc = L.ROC @ db
    dX = np.hstack([-L.ROC @ R.T, L.ROC @ sk(Xb)])          # dX_c0 / [dp, dth]
    dd = np.hstack([np.zeros((3, 3)), L.ROC @ sk(db)])      # dd_c  / [dp, dth]
    m = np.cross(X, dc)
    dm = -sk(dc) @ dX + sk(X) @ dd
    l = L.Kinv.T @ m; dl = L.Kinv.T @ dm
    rho = np.linalg.norm(l[:2])
    out = []
    for e in ends:
        et = np.array([e[0], e[1], 1.0]); r = l @ et / rho
        g = (et - r * np.array([l[0], l[1], 0.0]) / rho) / rho
        out.append(g @ dl)
    return np.array(out)


t, gp, gq, gv = L.S.ground_truth()
worst = 0.0
for fi in (0, 200, 399):
    p = gp[fi]; R = L.S.quat_xyzw_to_R(gq[fi])
    for s in L.SRC:
        for cam in ('left', 'right'):
            ends, _ = L.visible_segment(p, R, s, cam)
            if ends is None:
                continue
            Jn = L.jac(lambda x: L.line_res(x, p, R, s, cam, ends))
            Ja = analytic(p, R, s, cam, ends)
            # sign of l is arbitrary; compare up to a global sign
            e = min(np.abs(Jn - Ja).max(), np.abs(Jn + Ja).max()) / np.abs(Jn).max()
            worst = max(worst, e)
print('max relative |J_num - J_analytic| over frames {0,200,399}, 4 beams, 2 cams:', f'{worst:.2e}')
