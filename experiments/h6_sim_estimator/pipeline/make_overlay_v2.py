"""Overlay video v2 (display only; renders, detections and estimators are unchanged).
Fixes the three problems of the first overlay videos:
  1. extra blobs near a source are drawn as RED boxes with their peak ratio to the core (not as a second green circle);
  2. a detected beam direction is drawn solid orange only if the filter would use it (model beam projects to >= 15 px and a direction was delivered),
     otherwise as a grey dashed line; the model beam direction at the true pose is drawn as a thin white line, with the angle difference printed;
  3. a per-frame count of usable beams and of extra blobs is printed.
usage: python -I make_overlay_v2.py T4 low_all4 medium_repeat2 high_all4"""
import math, pathlib, sys, types
import numpy as np
import cv2
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h6b as R
import simdata as S
import traj_ctx as C
import eskf as E

traj = sys.argv[1]; runs = sys.argv[2:]
C.set_trajectory(traj)
GAIN = 4.0
ROOT = pathlib.Path('C:/2_sim_for_Tyndall')
IMGROOT = (ROOT / 'outputs_traj' / traj) if traj != 'T1' else (ROOT / 'outputs')
OUT = ROOT / 'outputs/videos'
orc = R.oracle(); t, gp, gq, gv = S.ground_truth()
COL = {0: (0, 0, 255), 1: (0, 255, 0), 2: (255, 80, 80), 3: (255, 255, 255)}


def dashed(img, p, q, col, step=6):
    d = np.hypot(q[0] - p[0], q[1] - p[1])
    n = int(d // step)
    for k in range(0, n, 2):
        a = (int(p[0] + (q[0] - p[0]) * k / n), int(p[1] + (q[1] - p[1]) * k / n))
        b = (int(p[0] + (q[0] - p[0]) * (k + 1) / n), int(p[1] + (q[1] - p[1]) * (k + 1) / n))
        cv2.line(img, a, b, col, 1)


for run in runs:
    det = R.detections(run); active = R.CFG_RUNS[run]['active']
    vw = cv2.VideoWriter(str(OUT / f'v2_{run}_{traj}.mp4'), cv2.VideoWriter_fourcc(*'mp4v'), 20, (1280, 400 + 46))
    stats = dict(extra=0, usable=0, delivered=0, unused=0, n=0)
    for i in range(S.N_FRAMES):
        panels = []
        for cam in ('left', 'right'):
            im = cv2.imread(str(IMGROOT / run / cam / f'{i:06d}.png'))
            g = np.clip(im.astype(np.float32) * GAIN, 0, 255).astype(np.uint8)
            blobs = det[cam][i]; st = types.SimpleNamespace(p=gp[i], q=gq[i]); usable = extra = 0
            for si, s in enumerate(R.SRC):
                if si not in active:
                    continue
                o = orc.get((i, cam, si))
                if o is None:
                    continue
                near = sorted(((math.hypot(b['u'] - o[0], b['v'] - o[1]), b) for b in blobs), key=lambda tt: tt[0])
                core = near[0][1] if near and near[0][0] <= 8 else None
                if core is not None:
                    cv2.circle(g, (int(core['u']), int(core['v'])), 9, (0, 255, 0), 1)
                for d, b in near:
                    if b is core or d > 40:
                        continue
                    extra += 1
                    cv2.rectangle(g, (int(b['u']) - 4, int(b['v']) - 4), (int(b['u']) + 4, int(b['v']) + 4), (0, 0, 255), 1)
                    if core is not None:
                        cv2.putText(g, f"x{b['peak']/core['peak']:.2f}", (int(b['u']) + 6, int(b['v']) + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 0, 255), 1)
                th_m, Hl, length = E.line_angle(st, s['p'], s['d'], S.K, S.BASELINE, S.R_OC_B, cam)
                L = 55
                p0 = (o[0], o[1])
                cv2.line(g, (int(p0[0]), int(p0[1])), (int(p0[0] + L * math.cos(th_m)), int(p0[1] + L * math.sin(th_m))), (255, 255, 255), 1)
                if core is not None and core['shaft'] is not None:
                    th = core['shaft']['theta']
                    q = (core['u'] + L * math.cos(th), core['v'] + L * math.sin(th))
                    ok = length >= R.MIN_LINE_PX
                    if ok:
                        cv2.line(g, (int(core['u']), int(core['v'])), (int(q[0]), int(q[1])), (0, 140, 255), 2); usable += 1
                        err = abs(math.degrees(E.wrap(th - th_m)))
                        cv2.putText(g, f'{min(err, 180-err) if err>90 else err:.0f}deg', (int(q[0]) + 3, int(q[1])), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 140, 255), 1)
                        stats['usable'] += 1
                    else:
                        dashed(g, (core['u'], core['v']), q, (150, 150, 150)); stats['unused'] += 1
                    stats['delivered'] += 1
                stats['n'] += 1
            stats['extra'] += extra
            cv2.putText(g, f'{cam}: usable beams {usable}  extra blobs {extra}', (8, 392), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
            panels.append(g)
        head = np.zeros((46, 1280, 3), np.uint8)
        cv2.putText(head, f'{run} {traj}  t={i/20:.2f}s  display gain x{GAIN:g}   green circle=core  red box=extra blob (xratio of core peak)  orange=beam direction used  grey dashed=delivered but unused  white=model beam at true pose',
                    (8, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
        cv2.putText(head, 'number next to an orange line = angle difference between the detected and the model direction', (8, 38), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
        vw.write(np.vstack([head, np.hstack(panels)]))
        if i == 150:
            cv2.imwrite(str(OUT / f'v2_{run}_{traj}_frame150.png'), np.vstack([head, np.hstack(panels)]))
    vw.release()
    print(run, traj, 'source observations', stats['n'], '| beams delivered', stats['delivered'], '| used', stats['usable'], '| delivered but unused', stats['unused'], '| extra blobs', stats['extra'])
