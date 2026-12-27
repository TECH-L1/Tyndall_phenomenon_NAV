"""H13 detection caches: the detected core centre is shifted by a fixed offset, and the beam direction is
recomputed about the shifted centre with two methods.

  M0 : current method (uncentred second moment about the centre, detect.shaft_direction)
  M1 : line fit (second moment about the weighted mean of the shaft pixels; the centre only selects the
       annulus and resolves the sign)
Offsets: direction 'u' (+x) or 'v' (+y), magnitude 1, 2, 3, 5 px, plus 'none' 0. The shifted centre is used for BOTH
the point measurement and the beam direction (a fog-biased core feeds both).
Output: C:/2_sim_for_Tyndall/outputs/detections_h13/<run>.json with key "<method>|<dir>|<mag>" -> {left, right}.
usage: python -I make_offset_cache.py run [run ...]
"""
import json, pathlib, sys
from multiprocessing import Pool
import numpy as np
import cv2
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import detect as D
import detect_b as DB

SIM = pathlib.Path('C:/2_sim_for_Tyndall')
OUT = SIM / 'outputs/detections_h13'
MAGS = [1.0, 2.0, 3.0, 5.0]
VARIANTS = [('none', 0.0)] + [(d, m) for d in ('u', 'v') for m in MAGS]


def shaft(sub, u, v, method):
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
    sw = wgt.sum()
    mean_dir = np.array([(wgt * ex).sum(), (wgt * ey).sum()]) / sw
    if method == 'M0':
        Sxx, Syy, Sxy = (wgt * ex * ex).sum(), (wgt * ey * ey).sum(), (wgt * ex * ey).sum()
        M = np.array([[Sxx, Sxy], [Sxy, Syy]]) / sw
    else:
        cx_, cy_ = ex - mean_dir[0], ey - mean_dir[1]
        Sxx, Syy, Sxy = (wgt * cx_ * cx_).sum(), (wgt * cy_ * cy_).sum(), (wgt * cx_ * cy_).sum()
        M = np.array([[Sxx, Sxy], [Sxy, Syy]]) / sw
    evals, evecs = np.linalg.eigh(M)
    if evals[0] <= 1e-9 or evals[1] / evals[0] < D.SHAFT_MIN_ANISO:
        return None
    d = evecs[:, 1]
    if mean_dir @ d < 0:
        d = -d
    return dict(theta=float(np.arctan2(d[1], d[0])), aniso=float(evals[1] / evals[0]), npix=npix)


def one(args):
    run, eye, i = args
    img = cv2.imread(str(SIM / 'outputs' / run / eye / f'{i:06d}.png'))
    luma = DB.to_value(img)
    blobs = D.detect_blobs(luma)
    sub = D.background_subtracted(luma)
    res = {}
    for method in ('M0', 'M1'):
        for dname, mag in VARIANTS:
            dx, dy = (mag, 0.0) if dname == 'u' else (0.0, mag) if dname == 'v' else (0.0, 0.0)
            fr = []
            for b in blobs:
                u2, v2 = b['u'] + dx, b['v'] + dy
                fr.append(dict(u=u2, v=v2, peak=b['peak'], area=b['area'], shaft=shaft(sub, u2, v2, method)))
            res[f'{method}|{dname}|{mag:g}'] = fr
    return res


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for run in sys.argv[1:]:
        if (OUT / f'{run}.json').exists():
            print('cached', run); continue
        jobs = [(run, eye, i) for eye in ('left', 'right') for i in range(400)]
        with Pool(6) as p:
            res = p.map(one, jobs, chunksize=20)
        out = {}
        for key in res[0]:
            out[key] = {'left': [r[key] for r in res[:400]], 'right': [r[key] for r in res[400:]]}
        (OUT / f'{run}.json').write_text(json.dumps(out)); print('done', run)


if __name__ == '__main__':
    main()
