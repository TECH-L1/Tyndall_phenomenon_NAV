import argparse
import csv
import math
import pathlib
import shutil
import sys
sys.dont_write_bytecode = True

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import simdata as S
import traj_kin as TK
import traj_ctx as C
import run_imu_realnoise as RN
import traj_lib as TL

# C:/3_legaacy was renamed to C:/99_legaacy; run_imu_realnoise.py is hash-frozen (H15R), so redirect here.
_MOVED = pathlib.Path(str(RN.NOISE).replace('3_legaacy', '99_legaacy', 1))
if not RN.NOISE.exists() and _MOVED.exists():
    RN.NOISE = _MOVED


def timestamp(index, rate):
    return int(round(index * 1_000_000_000 / rate))


def matrix_yaml(mat):
    return '[' + ', '.join(format(float(x), '.17g') for x in np.asarray(mat).ravel()) + ']'


def write_sensor(path, sensor_type, transform, rate, extra=''):
    path.write_text('sensor_type: ' + sensor_type + '\ncomment: synthetic FLU body\nT_BS:\n  rows: 4\n  cols: 4\n  data: ' + matrix_yaml(transform) + '\nrate_hz: ' + str(rate) + '\n' + extra, encoding='utf-8')


def velocity(name, t):
    # Derivative of traj_lib.pose's cosine bumps; its clamped endpoints have zero slope.
    s = min(max(t - TL.T_STATIC, 0.0), TL.T_MOVE)
    def d(k):
        return 0.5 * k * (2 * math.pi / TL.T_MOVE) * math.sin(k * (2 * math.pi / TL.T_MOVE) * s)
    if name == 'T1': return [0.9 * d(1), 0, 0]
    if name == 'T2': return [0, 0.40 * d(1), 0]
    if name == 'T3': return [0, 0, 0.25 * d(1)]
    if name == 'T4': return [0.35 * d(1), 0.30 * d(2), 0.15 * d(3)]
    if name == 'T5': return [0.40 * d(1), 0.60 * d(2), 0.15 * d(1)]
    return [0.35 * d(3), 0.30 * d(6), 0.15 * d(9)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--traj', required=True, choices=['T1','T2','T3','T4','T5','T6'])
    ap.add_argument('--cond', required=True)
    ap.add_argument('--seed', required=True, type=int)
    ap.add_argument('--noise', choices=['real','orig'], default='real')
    a = ap.parse_args()
    if not a.cond or pathlib.PurePath(a.cond).name != a.cond or a.cond in ('.', '..'):
        ap.error('cond must be a single directory name')
    source = S.SIM / ('outputs' if a.traj == 'T1' else 'outputs_traj')
    if a.traj != 'T1': source = source / a.traj
    source = source / a.cond
    files = [sorted((source / eye).glob('*.png')) for eye in ('left','right')]
    expected = [f'{i:06d}.png' for i in range(S.N_FRAMES)]
    if any([p.name for p in fs] != expected for fs in files):
        raise ValueError('images must contain exactly the expected paired six-digit frames')
    C.set_trajectory(a.traj)
    t, p, q, _ = S.ground_truth()
    v = np.array([velocity(a.traj, ti) for ti in t])
    original = RN._ORIG
    g, acc = (RN.real_noisy_imu if a.noise == 'real' else original)(1000 + a.seed)
    direct = np.column_stack((g, acc))
    out = S.SIM / 'outputs_euroc' / f'{a.traj}_{a.cond}_s{a.seed}'
    out.mkdir(parents=True, exist_ok=True)
    mav = out / 'mav0'
    cfg = out / 'config'
    cfg.mkdir(parents=True, exist_ok=True)
    T = []
    for eye, fs, off in zip(('cam0','cam1'), files, (S.BASELINE / 2, -S.BASELINE / 2)):
        dest = mav / eye
        (dest / 'data').mkdir(parents=True, exist_ok=True)
        tb = np.eye(4); tb[:3,:3] = S.R_OC_B.T; tb[:3,3] = [0,off,0]
        T.append(tb)
        with (dest / 'data.csv').open('w', newline='', encoding='utf-8') as f:
            w = csv.writer(f, lineterminator='\n'); w.writerow(['#timestamp [ns]','filename'])
            for i, src in enumerate(fs):
                filename = str(timestamp(i, S.FPS)) + '.png'
                shutil.copyfile(src, dest / 'data' / filename)
                w.writerow([timestamp(i, S.FPS), filename])
        intr = [S.K[0,0], S.K[1,1], S.K[0,2], S.K[1,2]]
        extra = 'resolution: ' + str(list(S.CAL['image_size'])) + '\ncamera_model: pinhole\nintrinsics: ' + matrix_yaml(intr) + '\ndistortion_model: radial-tangential\ndistortion_coefficients: [0, 0, 0, 0]\n'
        write_sensor(dest / 'sensor.yaml', 'camera', tb, S.FPS, extra)
    imu = mav / 'imu0'; imu.mkdir(parents=True, exist_ok=True)
    with (imu / 'data.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['#timestamp [ns]','w_RS_S_x [rad s^-1]','w_RS_S_y [rad s^-1]','w_RS_S_z [rad s^-1]','a_RS_S_x [m s^-2]','a_RS_S_y [m s^-2]','a_RS_S_z [m s^-2]'])
        for i, row in enumerate(direct): w.writerow([timestamp(i, S.IMU_HZ)] + [format(x, '.17g') for x in row])
    write_sensor(imu / 'sensor.yaml', 'imu', np.eye(4), S.IMU_HZ)
    gt = mav / 'state_groundtruth_estimate0'; gt.mkdir(parents=True, exist_ok=True)
    with (gt / 'data.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['#timestamp',' p_RS_R_x [m]',' p_RS_R_y [m]',' p_RS_R_z [m]',' q_RS_w []',' q_RS_x []',' q_RS_y []',' q_RS_z []',' v_RS_R_x [m s^-1]',' v_RS_R_y [m s^-1]',' v_RS_R_z [m s^-1]',' b_w_RS_S_x [rad s^-1]',' b_w_RS_S_y [rad s^-1]',' b_w_RS_S_z [rad s^-1]',' b_a_RS_S_x [m s^-2]',' b_a_RS_S_y [m s^-2]',' b_a_RS_S_z [m s^-2]'])
        for i in range(len(t)):
            row = list(p[i]) + [q[i,3], *q[i,:3]] + list(v[i]) + [0]*6
            w.writerow([timestamp(i, S.FPS)] + [format(x, '.17g') for x in row])
    write_sensor(gt / 'sensor.yaml', 'groundtruth', np.eye(4), S.FPS)
    chain = ''
    for i in range(2):
        chain += f'cam{i}:\n  T_imu_cam:\n' + ''.join('    - ' + matrix_yaml(row) + '\n' for row in T[i])
        chain += f'  camera_model: pinhole\n  distortion_model: radtan\n  distortion_coeffs: [0, 0, 0, 0]\n  intrinsics: {matrix_yaml(intr)}\n  resolution: {list(S.CAL["image_size"])}\n  rostopic: /cam{i}/image_raw\n  timeshift_cam_imu: 0.0\n'
    (cfg / 'kalibr_imucam_chain.yaml').write_text(chain, encoding='utf-8')
    if a.noise == 'orig':
        gn, an = S.GYRO_STD / math.sqrt(S.IMU_HZ), S.ACCEL_STD / math.sqrt(S.IMU_HZ)
        values = [gn, 0., an, 0.]
        why = '# Independent sampled white noise: density = per-sample std / sqrt(rate); constant bias has zero random walk.\n'
    else:
        values = [7.3e-4, 1e-5, 3.6e-3, 1e-4]
        why = '# Measured ADIS16448 blocks: densities = matched Q of H15R (per-sample std 7.31e-3 rad/s, 0.0363 m/s^2 times sqrt(0.01 s)); random walks = untuned filter values (not estimated from the series).\n'
    (cfg / 'kalibr_imu_chain.yaml').write_text(why + 'imu0:\n  accelerometer_noise_density: ' + str(values[2]) + '\n  accelerometer_random_walk: ' + str(values[3]) + '\n  gyroscope_noise_density: ' + str(values[0]) + '\n  gyroscope_random_walk: ' + str(values[1]) + '\n  rostopic: /imu0\n  time_offset: 0.0\n  update_rate: ' + str(S.IMU_HZ) + '\n', encoding='utf-8')
    (cfg / 'estimator_config.yaml').write_text('%YAML:1.0\nverbosity: "INFO"\nuse_stereo: true\nmax_cameras: 2\ncalib_camimu_dt: false\ncalib_cam_extrinsics: false\ncalib_cam_intrinsics: false\nrelative_config_imucam: "kalibr_imucam_chain.yaml"\nrelative_config_imu: "kalibr_imu_chain.yaml"\n', encoding='utf-8')
    parsed = np.loadtxt(imu / 'data.csv', delimiter=',', skiprows=1)[:,1:]
    print('imu_max_abs_diff:', np.max(np.abs(parsed - direct)))
    sources = [{'p': np.asarray(x, dtype=float)} for x in S.CAL['source_map_right_handed_m'].values()]
    oracle = TK.oracle_projection(a.traj, sources)
    error = 0.
    for i in range(len(t)):
        R = S.quat_xyzw_to_R(q[i])
        for j, eye in enumerate(('left','right')):
            for k, src in enumerate(sources):
                xc = T[j][:3,:3].T @ (R.T @ (src['p'] - p[i]) - T[j][:3,3])
                uv = (S.K @ xc)[:2] / xc[2]
                error = max(error, float(np.max(np.abs(uv - oracle[(i,eye,k)][:2]))))
    print('projection_max_abs_diff_px:', error)
    print('output:', out)

if __name__ == '__main__':
    main()
