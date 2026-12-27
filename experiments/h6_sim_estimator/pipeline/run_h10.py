"""H10 runner = run_h8.py plus run definitions for the generated env maps (active sources only matter for the diagnostic 'mis_pt').
env_* maps: all four sources on. envoff_* maps: none."""
import argparse, json, pathlib, sys
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h7 as H
import run_h6b as R
import traj_ctx as C


def init(name):
    C.set_trajectory(name)
    for key in ('env_f010_i0500', 'env_f010_i4500', 'env_f020_i0500', 'env_f020_i1500', 'env_f020_i4500', 'env_f040_i0500', 'env_f040_i4500',
                'env_f080_i0500', 'env_f080_i1500', 'env_f080_i4500', 'env_f120_i0500', 'env_f120_i4500', 'env_f0250_i1500', 'env_f0250_i4500',
                'env_f0500_i1500', 'env_f0500_i4500', 'env_f1000_i1500', 'env_f1000_i4500'):
        R.CFG_RUNS[key] = {'id': key, 'active': [0, 1, 2, 3]}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('runs', nargs='+'); ap.add_argument('--traj', required=True)
    ap.add_argument('--rule', default='R1'); ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--seed0', type=int, default=400); ap.add_argument('--seeds', type=int, default=30)
    ap.add_argument('--ests', default='B1,B2'); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    jobs = [(r, e, a.seed0 + s, a.rule, a.scale) for r in a.runs for e in a.ests.split(',') for s in range(a.seeds)]
    with Pool(6, initializer=init, initargs=(a.traj,)) as p:
        res = p.map(H.run_one, jobs, chunksize=4)
    for r in res: r['traj'] = a.traj
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / f'h10_{a.traj}_{a.rule}_{a.ests.replace(",", "")}_{len(a.runs)}runs.json').write_text(json.dumps(res)); print('wrote', len(res))
