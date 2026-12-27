"""H8 runner: H7 estimators/rules on another trajectory.
usage: python -I run_h8.py --traj T2 --rule R1 --seed0 200 --seeds 30 --out DIR run_id [run_id ...]"""
import argparse, json, pathlib, sys
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h7 as H
import traj_ctx as C


def init(name):
    C.set_trajectory(name)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('runs', nargs='+'); ap.add_argument('--traj', required=True)
    ap.add_argument('--rule', default='R1'); ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--seed0', type=int, default=200); ap.add_argument('--seeds', type=int, default=30)
    ap.add_argument('--ests', default='B1,B2'); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    jobs = [(r, e, a.seed0 + s, a.rule, a.scale) for r in a.runs for e in a.ests.split(',') for s in range(a.seeds)]
    with Pool(6, initializer=init, initargs=(a.traj,)) as p:
        res = p.map(H.run_one, jobs, chunksize=4)
    for r in res:
        r['traj'] = a.traj
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    name = f'h8_{a.traj}_{a.rule}_{a.ests.replace(",", "")}_{"_".join(a.runs)[:50]}.json'
    (out / name).write_text(json.dumps(res)); print('wrote', name, len(res))
