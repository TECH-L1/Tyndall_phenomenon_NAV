"""Video of the first seconds of a high-fog run (T4, high_all4, B1, rule R1, assumed point noise 1 px): what the filter predicts,
which blobs the detector delivers, which blob the association picks, and whether it is the true core.
Left panel: a seed that gets wrong associations early (diverges later). Right panel: a seed without them.
Oracle projection is used only for drawing the true core and for labeling right or wrong.
usage: python -I make_highfog_video.py"""
import math, pathlib, sys
import numpy as np
import cv2
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h7 as H
import run_h6b as R
import simdata as S
import traj_ctx as C
import eskf as E

C.set_trajectory('T4')
RUN = 'high_all4'
NF = 40
SC = 1.4
IMG = pathlib.Path('C:/2_sim_for_Tyndall/outputs_traj/T4') / RUN / 'left'
OUT = pathlib.Path('C:/2_sim_for_Tyndall/outputs/videos')
det = R.detections(RUN); orc = R.oracle()
t, gp, gq, gv = S.ground_truth()


def association(st, i):
    """Same pairing as run_h7.frame_update for the left camera, R1, evaluated on the state BEFORE the update."""
    blobs = det['left'][i]; info = []; pairs = []
    for si, s in enumerate(R.SRC):
        pr, Hm = E.point_pixel(st, s['p'], S.K, S.BASELINE, S.R_OC_B, 'left')
        Sm = Hm @ st.P @ Hm.T + np.eye(2) * R.SIG_PX ** 2
        Si = np.linalg.inv(Sm)
        cand = []
        for bi, b in enumerate(blobs):
            r = np.array([b['u'], b['v']]) - pr
            nis = float(r @ Si @ r)
            if nis <= R.GATE_PT:
                cand.append((nis, si, bi, b['peak']))
        if cand:
            pmax = max(c[3] for c in cand)
            cand = [c for c in cand if c[3] >= H.PEAK_FRAC * pmax]
        pairs += [(c[0], c[1], c[2]) for c in cand]
        info.append((si, pr, Sm, [c[2] for c in cand]))
    pairs.sort(); used_s, used_b = set(), set(); chosen = {}
    for nis, si, bi in pairs:
        if si in used_s or bi in used_b:
            continue
        used_s.add(si); used_b.add(bi); chosen[si] = bi
    return blobs, info, chosen


def run_seed(seed, draw):
    gyro, acc = S.noisy_imu(1000 + seed)
    rng_init = np.random.default_rng(2000 + seed); rng_det = np.random.default_rng(3000 + seed)
    st = H.make_filter(rng_init, gp[0], gq[0], 1.0)
    frames = []; wrong_total = 0
    for i in range(NF):
        if i > 0:
            for k in range(5 * (i - 1), 5 * i):
                st.propagate(gyro[k], acc[k], S.DT_IMU)
        if i <= R.ZUPT_END_FRAME:
            st.zupt(R.ZUPT_SIGMA)
        blobs, info, chosen = association(st, i)
        wrong_now = 0
        for si, bi in chosen.items():
            o = orc.get((i, 'left', si))
            if o is None or math.hypot(o[0] - blobs[bi]['u'], o[1] - blobs[bi]['v']) > 5.0:
                wrong_now += 1
        H.frame_update(st, RUN, i, False, rng_det, 'R1')
        wrong_total += wrong_now
        aerr = S.attitude_error_deg(st.q, gq[i])
        if draw:
            frames.append((i, blobs, info, chosen, wrong_now, wrong_total, aerr))
    return wrong_total, frames


def panel(rec, seed, title, color):
    i, blobs, info, chosen, wrong_now, wrong_total, aerr = rec
    im = cv2.imread(str(IMG / f'{i:06d}.png'))
    g = np.clip((im.astype(np.float32) / 255) ** 0.45 * 255, 0, 255).astype(np.uint8)
    g = cv2.resize(g, None, fx=SC, fy=SC, interpolation=cv2.INTER_LINEAR)
    f = lambda x: int(round(x * SC))
    for b in blobs:
        cv2.rectangle(g, (f(b['u']) - 4, f(b['v']) - 4), (f(b['u']) + 4, f(b['v']) + 4), (0, 220, 255), 1)
        cv2.putText(g, f"{b['peak']:.0f}", (f(b['u']) + 6, f(b['v']) - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 220, 255), 1)
    for si, pr, Sm, cand in info:
        w, v = np.linalg.eigh(Sm)
        ang = math.degrees(math.atan2(v[1, 1], v[0, 1]))
        cv2.ellipse(g, (f(pr[0]), f(pr[1])), (max(2, f(math.sqrt(R.GATE_PT * w[1]))), max(2, f(math.sqrt(R.GATE_PT * w[0])))), ang, 0, 360, (255, 200, 0), 1)
        cv2.drawMarker(g, (f(pr[0]), f(pr[1])), (255, 200, 0), cv2.MARKER_CROSS, 10, 1)
        o = orc.get((i, 'left', si))
        if o is not None:
            cv2.circle(g, (f(o[0]), f(o[1])), 9, (0, 255, 0), 1)
            cv2.putText(g, f'src{si+1}', (f(o[0]) - 14, f(o[1]) + 22), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
        if si in chosen:
            b = blobs[chosen[si]]; ok = o is not None and math.hypot(o[0] - b['u'], o[1] - b['v']) <= 5.0
            col = (0, 255, 0) if ok else (0, 0, 255)
            cv2.line(g, (f(pr[0]), f(pr[1])), (f(b['u']), f(b['v'])), col, 2)
            if not ok:
                cv2.putText(g, 'WRONG', (f(b['u']) + 6, f(b['v']) + 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 255), 1)
    cv2.rectangle(g, (0, 0), (g.shape[1], 44), (0, 0, 0), -1)
    cv2.putText(g, f'{title}  (seed {seed})', (8, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
    cv2.putText(g, f'frame {i} ({i/20:.2f} s)   wrong now {wrong_now}   wrong so far {wrong_total}   attitude error {aerr:.2f} deg', (8, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
    return g


# choose seeds from 200-229: most wrong associations in the first 40 frames versus none
res = {s: run_seed(s, False)[0] for s in range(200, 230)}
bad = max(res, key=res.get); good = min(res, key=res.get)
print('wrong associations in the first 40 frames:', res)
print('chosen: failing', bad, res[bad], '; clean', good)
_, fb = run_seed(bad, True); _, fg = run_seed(good, True)
OUT.mkdir(parents=True, exist_ok=True)
first = np.hstack([panel(fb[0], bad, 'Assumed noise 1 px: wrong associations occur', (0, 0, 255)), panel(fg[0], good, 'Assumed noise 1 px: no wrong associations', (0, 255, 0))])
h, w = first.shape[:2]
vw = cv2.VideoWriter(str(OUT / 'highfog_T4_first_seconds.mp4'), cv2.VideoWriter_fourcc(*'mp4v'), 4, (w, h + 40))
legend = np.zeros((40, w, 3), np.uint8)
cv2.putText(legend, 'green circle = true core | yellow box = detected blob (number = peak) | blue cross/ellipse = filter prediction and gate | line = chosen blob (green right, red wrong)',
            (8, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
for a, b_ in zip(fb, fg):
    vw.write(np.vstack([np.hstack([panel(a, bad, 'Assumed noise 1 px: wrong associations occur', (0, 0, 255)), panel(b_, good, 'Assumed noise 1 px: no wrong associations', (0, 255, 0))]), legend]))
vw.release()
cv2.imwrite(str(OUT / 'highfog_T4_frame00.png'), np.vstack([first, legend]))
mid = 6 if len(fb) > 6 else 0
cv2.imwrite(str(OUT / 'highfog_T4_frame06.png'), np.vstack([np.hstack([panel(fb[mid], bad, 'Assumed noise 1 px: wrong associations occur', (0, 0, 255)), panel(fg[mid], good, 'Assumed noise 1 px: no wrong associations', (0, 255, 0))]), legend]))
print('saved')
