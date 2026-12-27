"""Offline screening of source layouts (no rendering, no estimator). A layout is 4 sources, each with a position and a unit beam axis (right-handed world).
Over the camera poses of T1-T6 (every 1 s, left camera) a layout passes a frame if, for all 4 sources:
  - the source is in front of the camera (depth > 0.5 m) and at least 40 px from the image border;
  - the projected 1 m beam segment is at least 60 px long, and the beam direction leaves the core toward the image interior
    (the point 60 px along the beam direction is inside the image with 10 px margin);
  - no other source core lies within 130 px of this core, and no other source core lies within 70 px of the first 100 px of another source's beam line.
The score is the fraction of passed frames (1.0 = all) and the layouts are ranked by score, then by the smallest source margin.
usage: python -I design_layout.py [n_samples] [seed]"""
import math, sys, json
import numpy as np
sys.path.insert(0, 'C:/2_sim_for_Tyndall/scripts')
import traj_lib as TL

W, H, F, CX, CY = 640, 400, 320.0, 320.0, 200.0
R_OC_B = np.array([[0, -1, 0], [0, 0, -1], [1, 0, 0]], float)
OFF = np.array([0, TL.BASELINE / 2, 0.0])   # left camera in body FLU
FRAMES = []
for tn in ('T1', 'T2', 'T3', 'T4', 'T5', 'T6'):
    for t in range(0, 21, 1):
        x, y, z, ro, pi_, ya = TL.pose(tn, float(t))
        FRAMES.append((np.array([x, y, z]), np.array(TL.euler_to_R(ro, pi_, ya))))


def project(Xw, p, R):
    Xc = R_OC_B @ (R.T @ (Xw - p) - OFF)
    return Xc[2], np.array([F * Xc[0] / Xc[2] + CX, F * Xc[1] / Xc[2] + CY])


def physical_ok(src):
    """Static checks: the beam runs free for 1.5 m (stays above the floor and inside the room) and passes at least 0.25 m from every other source."""
    for i, s_ in enumerate(src):
        e = s_['p'] + 1.5 * s_['d']
        if e[2] < 0.05 or e[0] > 3.9 or abs(e[1]) > 1.9:
            return False
        for j, o in enumerate(src):
            if i != j:
                v = o['p'] - s_['p']; t = float(np.clip(v @ s_['d'], 0, 1.5))
                if np.linalg.norm(v - t * s_['d']) < 0.25:
                    return False
    return True


def evaluate(src):
    if not physical_ok(src):
        return 0.0, -1e9
    ok_frames = 0
    min_margin = 1e9
    for p, R in FRAMES:
        good = True
        core = []; end = []
        for s in src:
            z0, c = project(s['p'], p, R); z1, e = project(s['p'] + s['d'], p, R)
            if z0 < 0.5 or z1 < 0.5:
                good = False; break
            m = min(c[0], W - c[0], c[1], H - c[1]); min_margin = min(min_margin, m)
            L = np.linalg.norm(e - c)
            if m < 40 or L < 60:
                good = False; break
            dirv = (e - c) / L
            q = c + 60 * dirv
            if not (10 <= q[0] <= W - 10 and 10 <= q[1] <= H - 10):
                good = False; break
            core.append(c); end.append(dirv)
        if good:
            for i in range(4):
                for j in range(4):
                    if i == j:
                        continue
                    if np.linalg.norm(core[i] - core[j]) < 130:
                        good = False; break
                    # distance from core i to the first 100 px of beam j
                    v = core[i] - core[j]; tproj = float(np.clip(v @ end[j], 0, 100)); dist = np.linalg.norm(v - tproj * end[j])
                    if dist < 70:
                        good = False; break
                if not good:
                    break
        ok_frames += good
    return ok_frames / len(FRAMES), min_margin


def random_layout(rng):
    src = []
    for _ in range(4):
        p = np.array([rng.uniform(1.5, 3.2), rng.uniform(-0.9, 0.9), rng.uniform(0.5, 1.5)])
        while True:
            d = rng.normal(size=3); d /= np.linalg.norm(d)
            if d[0] < 0.3 and abs(d[2]) <= 0.55:
                break
        src.append(dict(p=p, d=d))
    return src


def current():
    CFG = json.load(open('C:/2_sim_for_Tyndall/config/experiment.json'))
    out = []
    for s in CFG['sources']:
        p = np.array(s['position_m'], float) * np.array([1, -1, 1]); d = np.array(s['beam_direction'], float) * np.array([1, -1, 1])
        out.append(dict(p=p, d=d / np.linalg.norm(d)))
    return out


if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    rng = np.random.default_rng(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
    print('current layout (score, min margin px):', evaluate(current()))
    best = []
    for k in range(n):
        lay = random_layout(rng)
        sc, mg = evaluate(lay)
        best.append((sc, mg, lay))
    best.sort(key=lambda b: (-b[0], -b[1]))
    for sc, mg, lay in best[:5]:
        print('score %.3f margin %.1f' % (sc, mg))
        for s in lay:
            print('   p=(%.2f, %.2f, %.2f) d=(%.2f, %.2f, %.2f)' % (*s['p'], *s['d']))
    print('layouts with score 1.0:', sum(b[0] >= 1.0 for b in best), 'of', n)
