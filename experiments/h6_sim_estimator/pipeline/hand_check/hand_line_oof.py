"""H20 hand check: beam as a surveyed 3D line when the source is outside the FOV.

Measurement: for each camera, the visible beam segment is clipped to the image; the residual is the
perpendicular pixel distance of the two clipped endpoints to the predicted image line l ~ K^-T (Xc0 x dc).
Single-epoch Fisher information over the 6-DOF pose [dp_w (3), dtheta_body (3)], numerical Jacobian,
right perturbation R' = R exp([dtheta]x) (same convention as eskf._dXc_dstate).
"""
import sys, math, json
sys.path.insert(0, 'D:/02_research/BRAIN/30_연구/Tyndall phenomenon/experiments/h6_sim_estimator/pipeline')
import numpy as np
import simdata as S

np.set_printoptions(precision=4, suppress=True, linewidth=170)
t, gp, gq, gv = S.ground_truth()
SRC = S.sources(); K = S.K; B = S.BASELINE; ROC = S.R_OC_B
W, H = S.CAL['image_size']
Kinv = np.linalg.inv(K)
BEAM_LEN = 4.0      # visible beam length along d [m] (assumption, scene scale)
ZMIN = 0.05         # near clip [m]


def expm(w):
    th = np.linalg.norm(w)
    if th < 1e-12:
        return np.eye(3)
    k = w / th; Kx = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(th) * Kx + (1 - math.cos(th)) * Kx @ Kx


def cam_off(cam):
    return np.array([0.0, 0.5 * B, 0.0]) if cam == 'left' else np.array([0.0, -0.5 * B, 0.0])


def to_cam(p, R, X, cam):
    return ROC @ (R.T @ (X - p) - cam_off(cam))


def proj(Xc):
    return np.array([K[0, 0] * Xc[0] / Xc[2] + K[0, 2], K[1, 1] * Xc[1] / Xc[2] + K[1, 2]])


def visible_segment(p, R, s, cam, n=4000):
    """Endpoints (2x2 px) of the beam part inside the image, or None. Also reports source-in-FOV flag."""
    pts = []
    for a in np.linspace(0.0, BEAM_LEN, n):
        Xc = to_cam(p, R, s['p'] + a * s['d'], cam)
        if Xc[2] <= ZMIN:
            continue
        u = proj(Xc)
        if 0 <= u[0] < W and 0 <= u[1] < H:
            pts.append(u)
    Xc0 = to_cam(p, R, s['p'], cam)
    src_in = Xc0[2] > ZMIN and 0 <= proj(Xc0)[0] < W and 0 <= proj(Xc0)[1] < H
    if len(pts) < 2:
        return None, src_in
    pts = np.array(pts)
    return np.array([pts[0], pts[-1]]), src_in


def image_line(p, R, s, cam):
    Xc0 = to_cam(p, R, s['p'], cam)
    dc = ROC @ (R.T @ s['d'])
    l = Kinv.T @ np.cross(Xc0, dc)
    return l / np.linalg.norm(l[:2])


def line_res(x, p, R, s, cam, ends):
    l = image_line(p + x[:3], R @ expm(x[3:]), s, cam)
    lref = image_line(p, R, s, cam)
    if l @ lref < 0:
        l = -l
    return np.array([l @ np.array([e[0], e[1], 1.0]) for e in ends])


def point_res(x, p, R, s, cam):
    return proj(to_cam(p + x[:3], R @ expm(x[3:]), s['p'], cam))


def jac(f, eps=1e-6):
    f0 = f(np.zeros(6)); J = np.zeros((len(f0), 6))
    for k in range(6):
        e = np.zeros(6); e[k] = eps
        J[:, k] = (f(e) - f(-e)) / (2 * eps)
    return J


def fisher(p, R, active, cams, use_point, use_line, sig_px):
    rows, info = [], []
    for si in active:
        s = SRC[si]
        for cam in cams:
            ends, src_in = visible_segment(p, R, s, cam)
            if use_point and src_in:
                rows.append(jac(lambda x: point_res(x, p, R, s, cam)))
            if use_line and ends is not None and np.linalg.norm(ends[1] - ends[0]) >= 20.0:
                rows.append(jac(lambda x: line_res(x, p, R, s, cam, ends)))
            info.append((si, cam, src_in, None if ends is None else round(float(np.linalg.norm(ends[1] - ends[0])), 1)))
    if not rows:
        return None, info
    Hm = np.vstack(rows)
    return Hm.T @ Hm / sig_px ** 2, info


def summarize(F):
    if F is None:
        return dict(rank=0)
    sv = np.linalg.svd(F, compute_uv=False)
    rank = int(np.sum(sv > sv[0] * 1e-9))
    out = dict(rank=rank, sv=sv)
    if rank == 6:
        C = np.linalg.inv(F)
        out['pos_mm'] = np.sqrt(np.diag(C[:3, :3])) * 1000
        out['att_deg'] = np.degrees(np.sqrt(np.diag(C[3:, 3:])))
    return out


def nullspace(F):
    U, sv, Vt = np.linalg.svd(F)
    return Vt[sv < sv[0] * 1e-9]


if __name__ == '__main__':
    i = 0
    p0 = gp[i]; R0 = S.quat_xyzw_to_R(gq[i])
    ALL = [0, 1, 2, 3]
    res = {}

    print('=== (1) analytic check: mono, one beam, nominal pose -> expect rank 2, null contains t||d and rot about n')
    for si in ALL:
        F, info = fisher(p0, R0, [si], ['left'], False, True, 1.0)
        if F is None:
            print(si, 'no segment', info); continue
        N = nullspace(F)
        s = SRC[si]; c = p0 + R0 @ cam_off('left')
        n_w = np.cross(s['p'] - c, s['d']); n_w /= np.linalg.norm(n_w)
        v_par = np.r_[s['d'], 0, 0, 0]
        v_rot = np.r_[0, 0, 0, R0.T @ n_w]
        res_par = np.linalg.norm(v_par - N.T @ (N @ v_par)); res_rot = np.linalg.norm(v_rot - N.T @ (N @ v_rot))
        print(f'src{si+1} rank {summarize(F)["rank"]}  |t||d - proj_null| {res_par:.2e}  |rot_n - proj_null| {res_rot:.2e}')

    print('=== (2) nominal pose (sources in FOV), stereo, sig 0.5 px')
    for name, up, ul in [('point only', True, False), ('line only', False, True), ('point+line', True, True)]:
        F, info = fisher(p0, R0, ALL, ['left', 'right'], up, ul, 0.5)
        sm = summarize(F)
        print(f'{name:11s} rank {sm["rank"]}', 'pos mm', sm.get('pos_mm'), 'att deg', sm.get('att_deg'))
    print('segments', info)

    print('=== (3) yaw sweep: camera yawed by psi about world z; sources out of FOV, beam only')
    table = []
    for psi in range(-90, 91, 5):
        Rz = expm(np.array([0, 0, math.radians(psi)]))
        R = Rz @ R0
        row = dict(psi=psi)
        for key, act, cams in [('mono1', [0], ['left']), ('stereo1', [0], ['left', 'right']),
                               ('stereo2', [0, 1], ['left', 'right']), ('stereo4', ALL, ['left', 'right']),
                               ('mono4', ALL, ['left'])]:
            F, info = fisher(p0, R, act, cams, False, True, 0.5)
            sm = summarize(F)
            row[key] = (sm['rank'], None if 'pos_mm' not in sm else float(np.linalg.norm(sm['pos_mm'])),
                        None if 'att_deg' not in sm else float(np.linalg.norm(sm['att_deg'])))
        _, info = fisher(p0, R, ALL, ['left'], True, True, 0.5)
        row['src_in_fov'] = sum(1 for x in info if x[2])
        row['beams_visible'] = sum(1 for x in info if x[3] and x[3] >= 20)
        table.append(row)
        print(row)

    print('=== (4) representative out-of-FOV pose: pick |psi| with 0 sources in FOV and most beams visible')
    cand = [r for r in table if r['src_in_fov'] == 0]
    best = max(cand, key=lambda r: (r['beams_visible'], -abs(r['psi']))) if cand else None
    print('chosen', best and best['psi'])
    if best:
        R = expm(np.array([0, 0, math.radians(best['psi'])])) @ R0
        for key, act, cams in [('mono1', [0], ['left']), ('stereo1', [0], ['left', 'right']),
                               ('stereo4', ALL, ['left', 'right']), ('mono4', ALL, ['left'])]:
            for sig in (0.5, 1.0):
                F, info = fisher(p0, R, act, cams, False, True, sig)
                sm = summarize(F)
                print(key, 'sig', sig, 'rank', sm['rank'], 'sv', sm.get('sv'), 'pos mm', sm.get('pos_mm'), 'att deg', sm.get('att_deg'))
                if sm['rank'] < 6 and F is not None:
                    print('   null basis [dp(3), dth(3)]:', nullspace(F))
        print('segments', fisher(p0, R, ALL, ['left', 'right'], False, True, 0.5)[1])

    print('=== (5) pose grid along trajectory (frames x yaw x pitch), existing layout, line-only stereo sig 0.5 px')
    from collections import Counter
    cnt = Counter(); best_oof = None; full = []
    for fi in (0, 100, 200, 300, 399):
        pf = gp[fi]; Rf = S.quat_xyzw_to_R(gq[fi])
        for psi in range(-90, 91, 10):
            for th in range(-40, 41, 10):
                R = expm(np.array([0, 0, math.radians(psi)])) @ Rf @ expm(np.array([0, math.radians(th), 0]))
                F, info = fisher(pf, R, ALL, ['left', 'right'], False, True, 0.5)
                n_in = sum(1 for x in info if x[2])
                if n_in:
                    continue
                nb = len({x[0] for x in info if x[3] and x[3] >= 20})
                sm = summarize(F)
                cnt[(nb, sm['rank'])] += 1
                if sm['rank'] == 6:
                    full.append((float(np.linalg.norm(sm['pos_mm'])), float(np.linalg.norm(sm['att_deg']))))
                if sm['rank'] == 6 and (best_oof is None or np.linalg.norm(sm['pos_mm']) < best_oof[0]):
                    best_oof = (float(np.linalg.norm(sm['pos_mm'])), float(np.linalg.norm(sm['att_deg'])), fi, psi, th)
    print('out-of-FOV poses: (beams visible, rank) -> count', dict(sorted(cnt.items())))
    fa = np.array(full); print('full-rank out-of-FOV: n', len(fa), 'pos mm median/p95/max', np.median(fa[:,0]).round(2), np.percentile(fa[:,0],95).round(1), fa[:,0].max().round(1), 'att deg median/p95/max', np.median(fa[:,1]).round(3), np.percentile(fa[:,1],95).round(2), fa[:,1].max().round(2))
    print('best full-rank out-of-FOV pose (pos mm, att deg, frame, yaw, pitch):', best_oof)

    print('=== (6) line noise sensitivity at nominal pose (point fixed 0.5 px); line-only and point+line, stereo')
    for sl in (0.5, 2.0, 5.0):
        Fl, _ = fisher(p0, R0, ALL, ['left', 'right'], False, True, sl)
        Fp, _ = fisher(p0, R0, ALL, ['left', 'right'], True, False, 0.5)
        for name, F in (('line', Fl), ('point+line', Fl + Fp), ('point', Fp)):
            sm = summarize(F)
            print(f'sig_line {sl} {name:10s} pos mm {np.linalg.norm(sm["pos_mm"]):7.2f} att deg {np.linalg.norm(sm["att_deg"]):.3f}')
    # current B2 model = point pixel + image angle; its information along the line offset is absent
    print('  (angle-only model, sig 1 deg, for reference)')
    import eskf as E
    class St: pass
    st = St(); st.p = p0; st.q = gq[0]
    rows = []
    for s in SRC:
        for cam in ('left', 'right'):
            _, Hp = E.point_pixel(st, s['p'], K, B, ROC, cam); rows.append(Hp[:, [0, 1, 2, 6, 7, 8]] / 0.5)
            _, Hl, ln = E.line_angle(st, s['p'], s['d'], K, B, ROC, cam); rows.append(Hl[:, [0, 1, 2, 6, 7, 8]] / math.radians(1.0))
    Hm = np.vstack(rows); C = np.linalg.inv(Hm.T @ Hm)
    print(f'point+angle(1deg) pos mm {np.linalg.norm(np.sqrt(np.diag(C[:3,:3]))*1000):7.2f} att deg {np.linalg.norm(np.degrees(np.sqrt(np.diag(C[3:,3:])))):.3f}')

    print('=== (7) designed crossing layout: sources outside FOV by construction, beams cross the view')
    c0 = p0
    L3 = [dict(id='wall_L', p=c0 + np.array([1.5, 3.0, 0.4]), d=np.array([0.35, -1.0, -0.1])),
          dict(id='wall_R', p=c0 + np.array([2.5, -3.0, 0.2]), d=np.array([-0.2, 1.0, -0.05])),
          dict(id='ceil', p=c0 + np.array([1.2, 0.3, 2.0]), d=np.array([0.6, -0.2, -1.0]))]
    for s in L3:
        s['d'] = s['d'] / np.linalg.norm(s['d'])
    SRC_BAK = SRC[:]
    SRC[:] = L3
    for key, act, cams in [('mono wall_L', [0], ['left']), ('stereo wall_L', [0], ['left', 'right']),
                           ('mono 2 walls', [0, 1], ['left']), ('stereo 2 walls', [0, 1], ['left', 'right']),
                           ('mono 3', [0, 1, 2], ['left']), ('stereo 3', [0, 1, 2], ['left', 'right'])]:
        for sl in (0.5, 2.0):
            F, info = fisher(p0, R0, act, cams, False, True, sl)
            sm = summarize(F)
            print(f'{key:15s} sig {sl} rank {sm["rank"]}', 'pos mm', sm.get('pos_mm'), 'att deg', sm.get('att_deg'))
    print('segments', fisher(p0, R0, [0, 1, 2], ['left', 'right'], False, True, 0.5)[1])
    SRC[:] = SRC_BAK

    print('=== (8) plane-normal design rule: position part of info lies in span of n_k = (p_k - c) x d_k')
    for s in L3:
        n = np.cross(s['p'] - p0, s['d']); print(s['id'], 'unit normal (world)', n / np.linalg.norm(n))
    L4 = L3[:2] + [dict(id='side_vertical', p=c0 + np.array([2.0, 1.68, 2.2]), d=np.array([0.0, 0.0, -1.0]))]
    n = np.cross(L4[2]['p'] - p0, L4[2]['d']); print('side_vertical unit normal', n / np.linalg.norm(n))
    SRC[:] = L4
    for key, act, cams in [('mono 3 (2 walls+vertical)', [0, 1, 2], ['left']), ('stereo 3 (2 walls+vertical)', [0, 1, 2], ['left', 'right'])]:
        for sl in (0.5, 2.0):
            F, info = fisher(p0, R0, act, cams, False, True, sl)
            sm = summarize(F)
            print(f'{key:28s} sig {sl} rank {sm["rank"]}', 'pos mm', sm.get('pos_mm'), 'att deg', sm.get('att_deg'))
    print('segments', fisher(p0, R0, [0, 1, 2], ['left', 'right'], False, True, 0.5)[1])
    SRC[:] = SRC_BAK
