"""H19 (H9R) runner: H9 survey/calibration sensitivity re-run with measured ADIS16448 IMU noise and the matched filter Q. Seeds 1400-1429, T1 and T4.
Everything except the IMU noise and Q is run_h9.py (imported unchanged).
usage: python -I run_h9r.py --traj T4 --seed0 1400 --seeds 30 --out DIR"""
import argparse, json, pathlib, sys
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_h9 as R9
import run_h6b as R
import simdata as S
import run_imu_realnoise as N

Q_REAL = (7.3e-4, 3.6e-3, 1e-5, 1e-4)


def job(a):
    S.noisy_imu = N.real_noisy_imu
    R.Q_PARAMS = Q_REAL
    return R9.job(a)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--traj', required=True)
    ap.add_argument('--seed0', type=int, default=1400)
    ap.add_argument('--seeds', type=int, default=30)
    ap.add_argument('--out', required=True)
    ap.add_argument('--factors', default=','.join(R9.LEVELS))
    ap.add_argument('--smoke', action='store_true')
    a = ap.parse_args()
    jobs = [('medium_repeat2', 'B0', a.seed0 + s, 'R1', 'none', 0.0) for s in range(a.seeds)]
    for run in R9.CONDS:
        for est in ('B1', 'B2'):
            jobs += [(run, est, a.seed0 + s, 'R1', 'none', 0.0) for s in range(a.seeds)]
    for f in a.factors.split(','):
        for lv in R9.LEVELS[f]:
            for run in R9.CONDS:
                for est in ('B1', 'B2'):
                    jobs += [(run, est, a.seed0 + s, 'R1', f, lv) for s in range(a.seeds)]
    if a.smoke:
        jobs = jobs[:2]
    print('jobs', len(jobs), flush=True)
    with Pool(6, initializer=R9.init, initargs=(a.traj,)) as p:
        res = p.map(job, jobs, chunksize=6)
    for r in res:
        r['traj'] = a.traj
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / f'h9_{a.traj}.json').write_text(json.dumps(res)); print('wrote', len(res))
