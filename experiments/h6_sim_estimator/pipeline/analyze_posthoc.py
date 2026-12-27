"""POST-HOC (exploratory, not pre-registered): corrected medium condition and detector centroid bias vs oracle."""
import json, pathlib, sys
import numpy as np
from scipy.stats import wilcoxon
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import simdata as S

HERE = pathlib.Path(__file__).parent
res = json.loads(next((HERE.parent / 'results').glob('metrics_gate0_*.json')).read_text())
res_ph = json.loads(next((HERE.parent / 'results_posthoc').glob('metrics_*.json')).read_text())
DET = S.SIM / 'outputs/detections'
out = []
P = out.append


def g(rows, run, est, key):
    return np.array([r[key] for r in sorted(rows, key=lambda r: r['seed']) if r['run'] == run and r['est'] == est])


P('## Corrected medium condition (medium_repeat2..5 replace the modified medium_all4 map; POST-HOC)')
P('| run | est | pos RMSE m [5-95] | att RMSE deg [5-95] | acc pt | acc ang | mis-assoc |')
P('|---|---|---|---|---|---|---|')
for run in ('medium_repeat2', 'medium_repeat3', 'medium_repeat4', 'medium_repeat5'):
    for est in ('B1', 'B2'):
        pr, ar = g(res_ph, run, est, 'pos_rmse'), g(res_ph, run, est, 'att_rmse')
        P(f'| {run} | {est} | {np.median(pr):.3f} [{np.percentile(pr,5):.3f}-{np.percentile(pr,95):.3f}] | {np.median(ar):.3f} [{np.percentile(ar,5):.3f}-{np.percentile(ar,95):.3f}] | {np.median(g(res_ph,run,est,"acc_pt")):.0f} | {np.median(g(res_ph,run,est,"acc_ang")):.0f} | {np.median(g(res_ph,run,est,"mis_pt")):.0f} |')
b0 = g(res, 'gate0', 'B0', 'pos_rmse'), g(res, 'gate0', 'B0', 'att_rmse')
r = 'medium_repeat2'
rp = np.median(g(res_ph, r, 'B1', 'pos_rmse')) / np.median(b0[0]); ra = np.median(g(res_ph, r, 'B1', 'att_rmse')) / np.median(b0[1])
P(f'\nH6-1 at corrected medium: pos ratio {rp:.3f}, att ratio {ra:.3f} -> {"PASS" if rp<=.25 and ra<=.5 else "FAIL"}')
rp2 = np.median(g(res_ph, r, 'B2', 'pos_rmse')) / np.median(g(res_ph, r, 'B1', 'pos_rmse')); ra2 = np.median(g(res_ph, r, 'B2', 'att_rmse')) / np.median(g(res_ph, r, 'B1', 'att_rmse'))
P(f'no-harm at corrected medium (B2/B1): pos {rp2:.3f}, att {ra2:.3f} -> {"PASS" if rp2<=1.1 and ra2<=1.1 else "FAIL"}')

P('\n## Detector centroid bias vs oracle projection (evaluation use of oracle; active sources, blob within 15 px)')
P('| condition | eye | n matched / n expected | median dx px | median dy px | RMS offset px |')
P('|---|---|---|---|---|---|')
orc = {}
rows = np.genfromtxt(S.SIM / 'outputs/sensors/oracle_projection.csv', delimiter=',', skip_header=1, dtype=None, encoding='utf-8')
for fr, eye, sid, u, v, d, fov in rows:
    orc[(int(fr), eye, int(sid.split('_')[1]) - 1)] = (u, v)
cfg = S.runs()
for run in ('clear_all4', 'low_all4', 'medium_repeat2', 'high_all4'):
    det = json.loads((DET / f'{run}.json').read_text())
    for eye in ('left',):
        dx, dy, n, exp = [], [], 0, 0
        for i in range(400):
            for si in cfg[run]['active']:
                ou = orc[(i, eye, si)]
                exp += 1
                best = None
                for b in det[eye][i]:
                    dd = np.hypot(b['u'] - ou[0], b['v'] - ou[1])
                    if dd <= 15 and (best is None or dd < best[0]):
                        best = (dd, b['u'] - ou[0], b['v'] - ou[1])
                if best:
                    n += 1; dx.append(best[1]); dy.append(best[2])
        dx, dy = np.array(dx), np.array(dy)
        P(f'| {run} | {eye} | {n}/{exp} | {np.median(dx):+.2f} | {np.median(dy):+.2f} | {np.sqrt(np.mean(dx**2+dy**2)):.2f} |')
text = '\n'.join(out)
(HERE.parent / 'results_posthoc' / 'posthoc_summary.md').write_text(text, encoding='utf-8')
print(text)
