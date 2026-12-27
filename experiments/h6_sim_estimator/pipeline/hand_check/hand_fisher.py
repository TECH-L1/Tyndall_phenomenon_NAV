import sys, math, json
sys.path.insert(0, 'D:/02_research/BRAIN/30_연구/Tyndall phenomenon/experiments/h6_sim_estimator/pipeline')
import numpy as np
import simdata as S
import eskf as E
import run_h6b as R

np.set_printoptions(precision=4, suppress=True, linewidth=170)
t, gp, gq, gv = S.ground_truth()
SRC = S.sources(); K = S.K; B = S.BASELINE; ROC = S.R_OC_B
CFGR = S.runs()


class St: pass


def rows(i, active, use_beam, sig_px, sig_psi):
    st = St(); st.p = gp[i]; st.q = gq[i]
    Hs, ws = [], []
    for si in active:
        s = SRC[si]
        for cam in ('left', 'right'):
            pr, H = E.point_pixel(st, s['p'], K, B, ROC, cam)
            Hp = H[:, [0, 1, 2, 6, 7, 8]]
            Hs.append(Hp); ws.append(np.full(2, 1.0 / sig_px ** 2))
            if use_beam:
                th, Hl, ln = E.line_angle(st, s['p'], s['d'], K, B, ROC, cam)
                if ln >= R.MIN_LINE_PX:
                    Hs.append(Hl[:, [0, 1, 2, 6, 7, 8]]); ws.append(np.array([1.0 / sig_psi ** 2]))
    Hm = np.vstack(Hs); W = np.concatenate(ws)
    return Hm, W


def pose_cov(i, active, use_beam, sig_px, sig_psi=math.radians(3.0)):
    Hm, W = rows(i, active, use_beam, sig_px, sig_psi)
    Info = Hm.T @ (Hm * W[:, None])
    C = np.linalg.pinv(Info)
    sp = math.sqrt(np.trace(C[:3, :3])); sa = math.degrees(math.sqrt(np.trace(C[3:, 3:])))
    return sp, sa, C, Hm, W


SC = {'all4': [0, 1, 2, 3], 'pair_wide(1,4)': [0, 3], 'pair_narrow(1,2)': [0, 1], 'missing3(no src4)': [0, 1, 3]}
for frame in (0, 200):
    print('===== frame', frame)
    for name, act in SC.items():
        for beam in (False, True):
            sp, sa, C, Hm, W = pose_cov(frame, act, beam, 0.5, math.radians(1.0))
            sp1, sa1, *_ = pose_cov(frame, act, beam, 1.0, math.radians(3.0))
            print(f'{name:20s} beam={beam!s:5s} single-epoch sigma (0.5px,1deg): pos {sp*1000:7.2f} mm att {sa:6.3f} deg | assumed (1px,3deg): pos {sp1*1000:7.2f} mm att {sa1:6.3f} deg')

# per-axis attitude sigma for pair scenarios (roll about optical axis etc.)
print('--- per-axis attitude sigma deg (body axes x fwd,y left,z up) frame 0, 0.5px, 1deg')
for name, act in SC.items():
    for beam in (False, True):
        sp, sa, C, Hm, W = pose_cov(0, act, beam, 0.5, math.radians(1.0))
        print(name, beam, 'pos sig mm', np.sqrt(np.diag(C[:3, :3])) * 1000, 'att sig deg', np.degrees(np.sqrt(np.diag(C[3:, 3:]))))

# center offsets from the detection cache vs oracle (T1)
orc = R.oracle()
for run in ['clear_all4', 'low_all4', 'medium_repeat2', 'high_all4', 'medium_pair_wide', 'medium_pair_narrow']:
    det = R.detections(run)
    offs = []
    for i in range(S.N_FRAMES):
        for cam in ('left', 'right'):
            for si in CFGR[run]['active']:
                ou = orc.get((i, cam, si))
                if ou is None: continue
                best = None
                for b in det[cam][i]:
                    d = math.hypot(b['u'] - ou[0], b['v'] - ou[1])
                    if best is None or d < best: best = d
                if best is not None and best < 15:
                    offs.append(best)
    offs = np.array(offs)
    print(run, 'n', len(offs), 'median', round(float(np.median(offs)), 2), 'rms', round(float(np.sqrt(np.mean(offs ** 2))), 2), 'p95', round(float(np.percentile(offs, 95)), 2))
