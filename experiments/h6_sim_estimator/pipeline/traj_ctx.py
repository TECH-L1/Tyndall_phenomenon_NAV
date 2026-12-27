"""Point the (frozen) H6/H7 pipeline at another trajectory: GT, IMU, oracle projection and detection caches.
Call set_trajectory(name) in every process (use as Pool initializer). Frozen files are not modified."""
import json
import pathlib
import numpy as np
import simdata as S
import run_h6b as R
import traj_kin as K
import eskf as E
import eskf_mid as EM

SIMT = pathlib.Path('C:/2_sim_for_Tyndall/outputs_traj')
_STATE = {}


def set_trajectory(name):
    E.ESKF = EM.ESKFMid   # H8: midpoint-attitude strapdown for every trajectory, T1 included
    gt = K.ground_truth(name)
    S.ground_truth = lambda: gt
    S._CLEAN = K.clean_imu(name)
    orc = {k: (v[0], v[1]) for k, v in K.oracle_projection(name).items()}
    R.oracle = lambda: orc
    cache = {}

    def detections(run):
        if run not in cache:
            path = (SIMT / name / 'detections_b' / f'{run}.json') if name != 'T1' else (S.SIM / 'outputs/detections_b' / f'{run}.json')
            cache[run] = json.loads(path.read_text())
        return cache[run]
    R.detections = detections
    _STATE['name'] = name
