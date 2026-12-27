"""Point the (frozen) pipeline at the layout-L2 sources and run list (config/experiment_layout2.json) and at outputs_traj/<traj>/detections_b/.
Call set_layout() once, then set_traj(name) in every process. Frozen files are not modified."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import simdata as S
import run_h6b as R
import traj_ctx as C

LAYOUT = S.SIM / 'config/experiment_layout2.json'
SIMT = S.SIM / 'outputs_traj'


def set_layout(path=LAYOUT):
    cfg = json.loads(pathlib.Path(path).read_text())
    S.CFG['sources'] = cfg['sources']
    S.CFG['runs'] = cfg['runs']
    R.SRC = S.sources()
    R.CFG_RUNS = S.runs()


def set_traj(name):
    C.set_trajectory(name)   # GT, IMU, oracle with the patched sources
    cache = {}

    def detections(run):
        if run not in cache:
            cache[run] = json.loads((SIMT / name / 'detections_b' / f'{run}.json').read_text())
        return cache[run]
    R.detections = detections
