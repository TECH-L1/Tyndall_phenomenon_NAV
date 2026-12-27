"""H16 detection caches: same blobs as detections_b (max-channel reduction), plus the raw moments of the shaft pixels about the
detected core centre, so that the beam direction can be recomputed about any other origin (e.g. the filter-predicted source pixel).
Per blob: u, v, peak, area, shaft (as detections_b), mom = [sw, sx, sy, sxx, sxy, syy, npix] with sums over the selected annulus pixels
(weights w = background-subtracted value) of 1, e_x, e_y, e_x^2, e_x e_y, e_y^2, where e = pixel - core centre.
Output: C:/2_sim_for_Tyndall/outputs/detections_h16/<traj>/<run>.json ({"left": [frame][blob], "right": ...}).
usage: python -I make_h16_cache.py traj run [run ...]"""
import json, pathlib, sys
from multiprocessing import Pool
import numpy as np
import cv2
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import detect as D
import detect_b as DB

SIM = pathlib.Path('C:/2_sim_for_Tyndall')
OUT = SIM / 'outputs/detections_h16'


def moments(sub, u, v):
    h, w = sub.shape
    r = int(D.SHAFT_R_OUT) + 1
    y0, y1 = max(0, int(v) - r), min(h, int(v) + r + 1)
    x0, x1 = max(0, int(u) - r), min(w, int(u) + r + 1)
    ys, xs = np.mgrid[y0:y1, x0:x1]
    dx, dy = xs - u, ys - v
    rr = np.hypot(dx, dy)
    ann = (rr >= D.SHAFT_R_IN) & (rr <= D.SHAFT_R_OUT)
    val = np.clip(sub[y0:y1, x0:x1], 0, None)
    vmax = val[ann].max() if ann.any() else 0
    if vmax <= 1e-6:
        return None
    sel = ann & (val > D.SHAFT_REL_THR * vmax)
    npix = int(sel.sum())
    if npix < D.SHAFT_MIN_PIX:
        return None
    wgt = val[sel]; ex, ey = dx[sel], dy[sel]
    return [float(wgt.sum()), float((wgt * ex).sum()), float((wgt * ey).sum()), float((wgt * ex * ex).sum()), float((wgt * ex * ey).sum()), float((wgt * ey * ey).sum()), npix]


def one(args):
    traj, run, eye, i = args
    base = SIM / ('outputs' if traj == 'T1' else f'outputs_traj/{traj}')
    img = cv2.imread(str(base / run / eye / f'{i:06d}.png'))
    luma = DB.to_value(img)
    sub = D.background_subtracted(luma)
    out = []
    for b in D.detect_blobs(luma):
        b['shaft'] = D.shaft_direction(luma, b['u'], b['v'])
        b['mom'] = moments(sub, b['u'], b['v'])
        out.append(b)
    return out


def main():
    traj = sys.argv[1]
    (OUT / traj).mkdir(parents=True, exist_ok=True)
    for run in sys.argv[2:]:
        path = OUT / traj / f'{run}.json'
        if path.exists():
            print('cached', traj, run); continue
        jobs = [(traj, run, eye, i) for eye in ('left', 'right') for i in range(400)]
        with Pool(6) as p:
            res = p.map(one, jobs, chunksize=20)
        data = {'left': res[:400], 'right': res[400:]}
        # consistency check against the frozen detections_b cache (same blobs, same shaft angle)
        ref_path = (SIM / 'outputs/detections_b' / f'{run}.json') if traj == 'T1' else (SIM / 'outputs_traj' / traj / 'detections_b' / f'{run}.json')
        ref = json.loads(ref_path.read_text())
        bad = 0; n = 0
        for eye in ('left', 'right'):
            for i in range(0, 400, 7):
                a, b = data[eye][i], ref[eye][i]
                n += 1
                if len(a) != len(b) or any(abs(x['u'] - y['u']) > 1e-6 or abs(x['v'] - y['v']) > 1e-6 or ((x['shaft'] is None) != (y['shaft'] is None)) or (x['shaft'] and abs(x['shaft']['theta'] - y['shaft']['theta']) > 1e-9) for x, y in zip(a, b)):
                    bad += 1
        print('done', traj, run, 'consistency mismatches', bad, 'of', n, flush=True)
        path.write_text(json.dumps(data))


if __name__ == '__main__':
    main()
