"""Detections (max-channel detector detect_b) for rendered extra trajectories.
usage: python -I run_detect_traj.py T2 run1 run2 ...   -> C:/2_sim_for_Tyndall/outputs_traj/<traj>/detections_b/<run>.json"""
import json, pathlib, sys
from multiprocessing import Pool
import cv2
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import detect_b as detect

SIMT = pathlib.Path('C:/2_sim_for_Tyndall/outputs_traj')


def one(a):
    traj, run, eye, i = a
    img = cv2.imread(str(SIMT / traj / run / eye / f'{i:06d}.png'))
    if img is None:
        raise RuntimeError(f'missing {traj}/{run}/{eye}/{i}')
    return [dict(u=b['u'], v=b['v'], peak=b['peak'], area=b['area'], shaft=b['shaft']) for b in detect.detect_frame(img)]


if __name__ == '__main__':
    traj, runs = sys.argv[1], sys.argv[2:]
    out = SIMT / traj / 'detections_b'; out.mkdir(parents=True, exist_ok=True)
    for run in runs:
        if not all(len(list((SIMT / traj / run / e).glob('*.png'))) == 401 or len(list((SIMT / traj / run / e).glob('*.png'))) == 400 for e in ('left', 'right')):
            print('skip (frames missing):', traj, run); continue
        jobs = [(traj, run, e, i) for e in ('left', 'right') for i in range(400)]
        with Pool(6) as p:
            res = p.map(one, jobs, chunksize=20)
        (out / f'{run}.json').write_text(json.dumps({'run': run, 'left': res[:400], 'right': res[400:]}))
        print('done', traj, run)
