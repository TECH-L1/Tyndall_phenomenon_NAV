"""Image-only detectors for rendered stereo frames (no oracle projection is read here).

Inputs are 8-bit images; they are converted to luminance first so the detector sees what a
monochrome stereo pair would see (source colour is NOT used as an identity cue).

Two outputs per image:
  * blob candidates: sub-pixel centroids of compact bright spots (light-source cores);
  * shaft directions: for a given image position, the dominant direction of the scattered
    brightness around that position (orientation in the image plane, sign-resolved).
Association of blobs to surveyed sources is done by the estimator from its own prediction.
"""
import numpy as np
import cv2

# ---- fixed detector parameters (pre-specified in protocol.md; do not tune on results) ----
BG_SIGMA = 8.0          # px, Gaussian background used for top-hat style subtraction
CORE_REL_THR = 0.5      # core = pixels above this fraction of the local peak
BLOB_MIN_PEAK = 40      # minimum background-subtracted peak (DN) to count as a source core
BLOB_MAX_AREA = 400     # px, reject large saturated regions (floor reflections etc.)
CENTROID_HALF = 5       # px half window for the intensity-weighted centroid
SHAFT_R_IN = 10.0       # px, inner radius excluded around the core (halo/core bleed)
SHAFT_R_OUT = 70.0      # px, outer radius of the shaft analysis annulus
SHAFT_MIN_PIX = 40      # minimum bright pixels in the annulus
SHAFT_MIN_ANISO = 4.0   # minimum eigenvalue ratio of the (uncentred) second-moment matrix
SHAFT_REL_THR = 0.25    # shaft pixels = background-subtracted value above this fraction of annulus max


def to_luma(img_bgr):
    if img_bgr.ndim == 2:
        return img_bgr.astype(np.float32)
    b, g, r = [img_bgr[..., i].astype(np.float32) for i in range(3)]
    return 0.114 * b + 0.587 * g + 0.299 * r


def background_subtracted(luma):
    bg = cv2.GaussianBlur(luma, (0, 0), BG_SIGMA * 3.0)
    return luma - bg


def detect_blobs(luma):
    """Return list of dict(u, v, peak, area) for compact bright cores, sub-pixel centroids."""
    sub = background_subtracted(luma)
    # local maxima of a lightly smoothed map
    sm = cv2.GaussianBlur(sub, (0, 0), 1.2)
    dil = cv2.dilate(sm, np.ones((9, 9), np.uint8))
    peaks = np.argwhere((sm >= dil - 1e-6) & (sm > BLOB_MIN_PEAK))
    out = []
    h, w = luma.shape
    for v0, u0 in peaks:
        pk = sm[v0, u0]
        # connected core region above CORE_REL_THR * peak, limited to a window
        r = 25
        y0, y1 = max(0, v0 - r), min(h, v0 + r + 1)
        x0, x1 = max(0, u0 - r), min(w, u0 + r + 1)
        win = sm[y0:y1, x0:x1]
        mask = (win > CORE_REL_THR * pk).astype(np.uint8)
        n, lab = cv2.connectedComponents(mask, connectivity=8)
        l = lab[v0 - y0, u0 - x0]
        if l == 0:
            continue
        area = int((lab == l).sum())
        if area > BLOB_MAX_AREA:
            continue
        # intensity-weighted centroid around the peak using the raw background-subtracted map
        cy0, cy1 = max(0, v0 - CENTROID_HALF), min(h, v0 + CENTROID_HALF + 1)
        cx0, cx1 = max(0, u0 - CENTROID_HALF), min(w, u0 + CENTROID_HALF + 1)
        patch = np.clip(sub[cy0:cy1, cx0:cx1], 0, None)
        tot = patch.sum()
        if tot <= 0:
            continue
        ys, xs = np.mgrid[cy0:cy1, cx0:cx1]
        out.append(dict(u=float((patch * xs).sum() / tot), v=float((patch * ys).sum() / tot),
                        peak=float(pk), area=area))
    out.sort(key=lambda d: -d['peak'])
    return out


def shaft_direction(luma, u, v):
    """Dominant image-plane direction of scattered brightness leaving the point (u, v).

    Returns dict(theta, aniso, npix) with theta in radians (atan2(dv, du), sign resolved so the
    direction points toward where the brightness lies), or None if no usable shaft.
    """
    sub = background_subtracted(luma)
    h, w = luma.shape
    r = int(SHAFT_R_OUT) + 1
    y0, y1 = max(0, int(v) - r), min(h, int(v) + r + 1)
    x0, x1 = max(0, int(u) - r), min(w, int(u) + r + 1)
    ys, xs = np.mgrid[y0:y1, x0:x1]
    dx, dy = xs - u, ys - v
    rr = np.hypot(dx, dy)
    ann = (rr >= SHAFT_R_IN) & (rr <= SHAFT_R_OUT)
    val = np.clip(sub[y0:y1, x0:x1], 0, None)
    vmax = val[ann].max() if ann.any() else 0
    if vmax <= 1e-6:
        return None
    sel = ann & (val > SHAFT_REL_THR * vmax)
    npix = int(sel.sum())
    if npix < SHAFT_MIN_PIX:
        return None
    wgt = val[sel]
    ex, ey = dx[sel], dy[sel]
    # uncentred second moment about the source point: a one-sided shaft gives a rank-1 matrix
    Sxx, Syy, Sxy = (wgt * ex * ex).sum(), (wgt * ey * ey).sum(), (wgt * ex * ey).sum()
    M = np.array([[Sxx, Sxy], [Sxy, Syy]]) / wgt.sum()
    evals, evecs = np.linalg.eigh(M)
    if evals[0] <= 1e-9 or evals[1] / evals[0] < SHAFT_MIN_ANISO:
        return None
    d = evecs[:, 1]
    mean_dir = np.array([(wgt * ex).sum(), (wgt * ey).sum()])
    if mean_dir @ d < 0:
        d = -d
    return dict(theta=float(np.arctan2(d[1], d[0])), aniso=float(evals[1] / evals[0]), npix=npix)


def detect_frame(img_bgr):
    luma = to_luma(img_bgr)
    blobs = detect_blobs(luma)
    for b in blobs:
        b['shaft'] = shaft_direction(luma, b['u'], b['v'])
    return blobs
