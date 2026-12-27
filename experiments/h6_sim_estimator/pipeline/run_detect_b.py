"""Detect blobs and shaft directions on every rendered frame and cache them as JSON.

Cache location (sim folder, not the vault): C:/2_sim_for_Tyndall/outputs/detections/<run>.json
The cache holds detector output only. No oracle projection is read here.
usage: python run_detect_b.py [run ...]   (default: all runs whose 400+400 frames exist)
"""
import json
import pathlib
import sys
from multiprocessing import Pool

import cv2

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import detect_b as detect  # noqa: E402

SIM = pathlib.Path('C:/2_sim_for_Tyndall')
OUT = SIM / 'outputs/detections_b'


def one(args):
    run, eye, i = args
    img = cv2.imread(str(SIM / 'outputs' / run / eye / f'{i:06d}.png'))
    if img is None:
        raise RuntimeError(f'missing frame {run}/{eye}/{i}')
    return [dict(u=b['u'], v=b['v'], peak=b['peak'], area=b['area'], shaft=b['shaft']) for b in detect.detect_frame(img)]


def ready(run):
    return all(len(list((SIM / 'outputs' / run / e).glob('*.png'))) == 400 for e in ('left', 'right')) \
        and json.loads((SIM / 'outputs' / run / 'render_status.json').read_text()).get('full') is True


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cfg = json.loads((SIM / 'config/experiment.json').read_text())
    runs = sys.argv[1:] or [r['id'] for r in cfg['runs']]
    for run in runs:
        if not ready(run):
            print('skip (not fully rendered):', run)
            continue
        if (OUT / f'{run}.json').exists():
            print('cached:', run)
            continue
        jobs = [(run, eye, i) for eye in ('left', 'right') for i in range(400)]
        with Pool(6) as p:
            res = p.map(one, jobs, chunksize=20)
        data = {'run': run, 'left': res[:400], 'right': res[400:]}
        (OUT / f'{run}.json').write_text(json.dumps(data))
        print('done:', run)


if __name__ == '__main__':
    main()
