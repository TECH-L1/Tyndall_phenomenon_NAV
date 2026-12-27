"""Diagnostic (descriptive, no estimator): per source, how often the detector delivers a beam direction, and how far it is from the
model angle at the true pose. Uses the oracle projection and ground truth for EVALUATION only.
usage: python -I diag_beam_usage.py [run]   (default medium_repeat2)"""
import math, pathlib, sys, types
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h6b as R
import simdata as S
import traj_ctx as C
import eskf as E

run = sys.argv[1] if len(sys.argv) > 1 else 'medium_repeat2'
out = []
for traj in ['T1', 'T2', 'T3', 'T4']:
    C.set_trajectory(traj)
    det = R.detections(run)
    orc = R.oracle()
    t, gp, gq, gv = S.ground_truth()
    stats = {}
    for si, s in enumerate(R.SRC):
        for cam in ('left', 'right'):
            n_vis = n_blob = n_shaft = n_len = 0
            errs = []
            for i in range(S.N_FRAMES):
                o = orc.get((i, cam, si))
                if o is None:
                    continue
                n_vis += 1
                best = None
                for b in det[cam][i]:
                    d = math.hypot(b['u'] - o[0], b['v'] - o[1])
                    if d <= 5.0 and (best is None or d < best[0]):
                        best = (d, b)
                if best is None:
                    continue
                n_blob += 1
                b = best[1]
                st = types.SimpleNamespace(p=gp[i], q=gq[i])
                th_m, Hl, length = E.line_angle(st, s['p'], s['d'], S.K, S.BASELINE, S.R_OC_B, cam)
                if length >= R.MIN_LINE_PX:
                    n_len += 1
                if b['shaft'] is not None:
                    n_shaft += 1
                    errs.append(abs(math.degrees(E.wrap(b['shaft']['theta'] - th_m))))
            stats[(si, cam)] = (n_vis, n_blob, n_shaft, n_len, errs)
    for si in range(len(R.SRC)):
        v = sum(stats[(si, c)][0] for c in ('left', 'right'))
        bl = sum(stats[(si, c)][1] for c in ('left', 'right'))
        sh = sum(stats[(si, c)][2] for c in ('left', 'right'))
        ln = sum(stats[(si, c)][3] for c in ('left', 'right'))
        er = sum((stats[(si, c)][4] for c in ('left', 'right')), [])
        e = f'median {np.median(er):.1f} deg, p95 {np.percentile(er, 95):.1f}' if er else 'n/a'
        out.append(f'{traj} {R.SRC[si]["id"]}: visible {v}, core detected {bl}, shaft delivered {sh} ({100*sh/max(bl,1):.0f} % of detected), projected length >= {R.MIN_LINE_PX:g} px {ln} ({100*ln/max(bl,1):.0f} %), angle error vs model at true pose: {e}')
text = '\n'.join(out)
print(text)
