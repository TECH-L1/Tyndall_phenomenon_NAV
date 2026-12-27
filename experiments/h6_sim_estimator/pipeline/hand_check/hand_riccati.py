"""Covariance (Riccati) analysis along the trajectory: the filter's covariance P(t) is propagated with the clean IMU and updated
with the measurement Jacobians H at the ground-truth pose, using the point/beam rows that the detector actually delivered
(detection cache). No noise is drawn and no state is estimated; the output is the covariance the filter would carry.
usage: python -I hand_riccati.py current|l2   (separate processes because the layout is patched globally)"""
import sys, math, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
import numpy as np
import simdata as S
import run_h6b as R
import eskf as E
import traj_ctx as C
import layout_ctx as LC

layout = sys.argv[1]
SIGP, SIGB = 1.0, math.radians(3.0)
Q = (7.3e-4, 3.6e-3, 1e-5, 1e-4)
if layout == 'l2':
    LC.set_layout()
    RUNS = {'pair_a': 'L2_medium_pair_a', 'pair_b': 'L2_medium_pair_b', 'tri': 'L2_medium_tri', 'all4': 'L2_medium_all4'}
else:
    RUNS = {'pair_wide': 'medium_pair_wide', 'pair_narrow': 'medium_pair_narrow', 'missing3': 'medium_missing3', 'all4': 'medium_repeat2'}


def run_cov(traj, run, use_beam):
    if layout == 'l2':
        LC.set_traj(traj)
    else:
        C.set_trajectory(traj)
    t, gp, gq, gv = S.ground_truth()
    gyro, acc = S._CLEAN
    det = R.detections(run)
    orc = R.oracle()
    active = R.CFG_RUNS[run]['active']
    P0 = np.diag([R.P0_POS ** 2] * 3 + [R.P0_VEL ** 2] * 3 + [R.P0_ATT ** 2] * 3 + [R.P0_BG ** 2] * 3 + [R.P0_BA ** 2] * 3)
    st = E.ESKF(gp[0], gv[0], gq[0], np.zeros(3), np.zeros(3), P0, *Q)
    att, pos = np.zeros(S.N_FRAMES), np.zeros(S.N_FRAMES)
    nb = 0
    for i in range(S.N_FRAMES):
        if i > 0:
            for k in range(5 * (i - 1), 5 * i):
                st.propagate(gyro[k], acc[k], S.DT_IMU)
        if i <= R.ZUPT_END_FRAME:
            st.zupt(R.ZUPT_SIGMA)
        for cam in ('left', 'right'):
            for si in active:
                ou = orc.get((i, cam, si))
                if ou is None:
                    continue
                blob = None
                for b in det[cam][i]:
                    if math.hypot(b['u'] - ou[0], b['v'] - ou[1]) <= 5.0:
                        blob = b
                        break
                if blob is None:
                    continue
                pr, H = E.point_pixel(st, R.SRC[si]['p'], S.K, S.BASELINE, S.R_OC_B, cam)
                st.update(np.zeros(2), H, np.eye(2) * SIGP ** 2)
                if use_beam and blob['shaft'] is not None:
                    th, Hl, ln = E.line_angle(st, R.SRC[si]['p'], R.SRC[si]['d'], S.K, S.BASELINE, S.R_OC_B, cam)
                    if ln >= R.MIN_LINE_PX:
                        st.update(np.zeros(1), Hl, np.array([[SIGB ** 2]]))
                        nb += 1
        att[i] = math.degrees(math.sqrt(np.trace(st.P[6:9, 6:9])))
        pos[i] = math.sqrt(np.trace(st.P[0:3, 0:3]))
    sl = slice(R.EVAL_START, S.N_FRAMES)
    return math.sqrt(np.mean(att[sl] ** 2)), math.sqrt(np.mean(pos[sl] ** 2)), nb


if __name__ == '__main__':
    for traj in ('T1', 'T2', 'T3', 'T4'):
        for name, run in RUNS.items():
            a1, p1, _ = run_cov(traj, run, False)
            a2, p2, nb = run_cov(traj, run, True)
            print('%s %-12s B1 att %.3f deg pos %.4f m | B2 att %.3f deg pos %.4f m | beam updates %d | ratio att %.2f' % (traj, name, a1, p1, a2, p2, nb, a2 / a1), flush=True)
