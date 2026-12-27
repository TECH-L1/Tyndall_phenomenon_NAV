"""Hill climbing on top of design_layout.evaluate (offline screening only). usage: python -I design_layout_climb.py [restarts] [iters] [seed]"""
import sys, numpy as np, json
sys.path.insert(0, '.')
import design_layout as DL

restarts = int(sys.argv[1]) if len(sys.argv) > 1 else 6
iters = int(sys.argv[2]) if len(sys.argv) > 2 else 600
rng = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 11)
BOX = np.array([[1.5, 3.2], [-0.9, 0.9], [0.5, 1.5]])
results = []
for r in range(restarts):
    best = None
    for _ in range(300):
        lay = DL.random_layout(rng); sc = DL.evaluate(lay)
        if best is None or sc > best[0]:
            best = (sc, lay)
    cur_sc, cur = best
    for it in range(iters):
        new = [dict(p=s['p'].copy(), d=s['d'].copy()) for s in cur]
        k = rng.integers(4)
        new[k]['p'] = np.clip(new[k]['p'] + rng.normal(0, 0.12, 3), BOX[:, 0], BOX[:, 1])
        d = new[k]['d'] + rng.normal(0, 0.12, 3); d /= np.linalg.norm(d)
        if abs(d[2]) > 0.55 or d[0] > 0.3:
            continue
        new[k]['d'] = d
        sc = DL.evaluate(new)
        if (sc[0], sc[1]) >= (cur_sc[0], cur_sc[1]):
            cur_sc, cur = sc, new
    results.append((cur_sc, cur))
    print('restart', r, 'score %.3f margin %.1f' % (cur_sc[0], cur_sc[1]), flush=True)
results.sort(key=lambda x: (-x[0][0], -x[0][1]))
sc, lay = results[0]
print('BEST score %.3f margin %.1f' % sc)
for s in lay:
    print('   p=[%.2f, %.2f, %.2f], d=[%.2f, %.2f, %.2f]' % (*s['p'], *s['d']))
json.dump([dict(p=s['p'].tolist(), d=s['d'].tolist()) for s in lay], open('C:/Users/taehwan.lee/AppData/Local/Temp/layout_best.json', 'w'))
