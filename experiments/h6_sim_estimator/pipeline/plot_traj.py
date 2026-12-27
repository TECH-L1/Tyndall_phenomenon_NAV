"""GT figure and per-scenario error figure for a trajectory of traj_lib. usage: python -I plot_traj.py T2 [--noscen]
Scenario errors: rule R1, seeds 200-229 (as in H8), median and 5-95 percentile; B1/B2 reduce to B0 when sources are off."""
import math, pathlib, sys
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import traj_kin as K, traj_ctx as C, simdata as S, run_h7 as H, run_h6b as R

OUT = pathlib.Path('C:/2_sim_for_Tyndall/outputs/plots')
SC = [('clear_all4', 'clear, 4 sources'), ('low_all4', 'low haze, 4 sources'), ('medium_repeat2', 'medium haze, 4 sources'),
      ('high_all4', 'high haze, 4 sources'), ('medium_pair_wide', 'medium, 2 wide sources'), ('medium_pair_narrow', 'medium, 2 close sources'),
      ('medium_missing3', 'medium, 3 sources'), ('medium_off', 'medium, sources off')]
DESC = {'T1': 'x 0.9 m + yaw -12 deg', 'T2': 'y 0.40 m + yaw -8 deg', 'T3': 'z 0.25 m + pitch +8 deg', 'T4': '6-DoF: x/y/z + roll 7, pitch 6, yaw -8 deg'}


def euler_deg(q):
    R_ = S.quat_xyzw_to_R(q)
    return [math.degrees(math.atan2(R_[2, 1], R_[2, 2])), math.degrees(-math.asin(max(-1, min(1, R_[2, 0])))), math.degrees(math.atan2(R_[1, 0], R_[0, 0]))]


def gt_figure(traj):
    t, p, q, v = K.ground_truth(traj)
    eul = np.array([euler_deg(qi) for qi in q]); src = S.sources(); cols = ['tab:red', 'tab:green', 'tab:blue', 'tab:gray']
    fig = plt.figure(figsize=(14, 8))
    ax = fig.add_subplot(2, 2, 1, projection='3d'); ax.plot(p[:, 0], p[:, 1], p[:, 2], 'k-', lw=2, label='camera path (GT)')
    ax.scatter(*p[0], c='g', s=40, label='start')
    for s, c in zip(src, cols):
        ax.scatter(*s['p'], c=c, s=60); e = s['p'] + 1.3 * s['d']; ax.plot([s['p'][0], e[0]], [s['p'][1], e[1]], [s['p'][2], e[2]], c=c, lw=1.5)
    ax.set_xlabel('X fwd [m]'); ax.set_ylabel('Y left [m]'); ax.set_zlabel('Z up [m]'); ax.set_title('3D GT path, sources and beam axes'); ax.legend(fontsize=7); ax.set_box_aspect((2.5, 1.5, 1))
    ax2 = fig.add_subplot(2, 2, 2); ax2.plot(p[:, 0], p[:, 1], 'k-')
    for s, c in zip(src, cols):
        ax2.scatter(s['p'][0], s['p'][1], c=c, s=50); e = s['p'] + 1.3 * s['d']; ax2.plot([s['p'][0], e[0]], [s['p'][1], e[1]], c=c, lw=1.2)
    ax2.set_title('top view'); ax2.axis('equal'); ax2.grid(alpha=.3); ax2.set_xlabel('X [m]'); ax2.set_ylabel('Y [m]')
    a3 = fig.add_subplot(4, 2, 5); [a3.plot(t, p[:, i], label='xyz'[i]) for i in range(3)]; a3.set_ylabel('position [m]'); a3.legend(ncol=3, fontsize=7); a3.grid(alpha=.3)
    a4 = fig.add_subplot(4, 2, 7); [a4.plot(t, v[:, i], label='v' + 'xyz'[i]) for i in range(3)]; a4.set_ylabel('velocity [m/s]'); a4.set_xlabel('time [s]'); a4.legend(ncol=3, fontsize=7); a4.grid(alpha=.3)
    a5 = fig.add_subplot(2, 2, 4); [a5.plot(t, eul[:, i], label=n) for i, n in enumerate(['roll', 'pitch', 'yaw'])]; a5.set_ylabel('attitude [deg] (ZYX; +pitch = nose down)'); a5.set_xlabel('time [s]'); a5.legend(fontsize=7); a5.grid(alpha=.3)
    for a in (a3, a4, a5): a.axvline(5, color='k', ls=':', lw=.8)
    fig.suptitle(f'{traj}: {DESC[traj]} (GT, identical for all scenarios)', fontsize=10); fig.tight_layout(); fig.savefig(OUT / f'gt_{traj}.png', dpi=120); plt.close(fig)


def init(traj): C.set_trajectory(traj)


def job(a):
    run, est, seed = a
    t, gp, gq, gv = S.ground_truth(); gyro, acc = S.noisy_imu(1000 + seed)
    st = H.make_filter(np.random.default_rng(2000 + seed), gp[0], gq[0], 1.0); rng = np.random.default_rng(3000 + seed)
    pe = np.zeros(400); ve = np.zeros(400); ae = np.zeros(400)
    for i in range(400):
        if i > 0:
            for k in range(5 * (i - 1), 5 * i): st.propagate(gyro[k], acc[k], S.DT_IMU)
        if i <= R.ZUPT_END_FRAME: st.zupt(R.ZUPT_SIGMA)
        if est in ('B1', 'B2'): H.frame_update(st, run, i, est == 'B2', rng, 'R1')
        pe[i] = np.linalg.norm(st.p - gp[i]); ve[i] = np.linalg.norm(st.v - gv[i]); ae[i] = S.attitude_error_deg(st.q, gq[i])
    return run, est, pe, ve, ae


def scenario_figure(traj):
    jobs = [('medium_off', 'B0', 200 + s) for s in range(30)] + [(r, e, 200 + s) for r, _ in SC if r != 'medium_off' for e in ('B1', 'B2') for s in range(30)]
    with Pool(6, initializer=init, initargs=(traj,)) as p: res = p.map(job, jobs, chunksize=3)
    store = {}
    for run, est, pe, ve, ae in res: store.setdefault((run, est), []).append((pe, ve, ae))
    tt = np.arange(400) / 20; cfg = S.runs(); colors = {'B0': '#777777', 'B1': '#1f77b4', 'B2': '#d62728'}
    fig, axs = plt.subplots(len(SC), 3, figsize=(15, 3.0 * len(SC)), sharex=True)
    for r, (run, label) in enumerate(SC):
        for est in ('B0', 'B1', 'B2'):
            key = ('medium_off', 'B0') if (est == 'B0' or run == 'medium_off') else (run, est)
            arr = np.array(store[key])
            for c in range(3):
                ax = axs[r, c]; ax.plot(tt, np.median(arr[:, c], 0), color=colors[est], lw=1.3, label=est if r == 0 and c == 0 else None)
                ax.fill_between(tt, np.percentile(arr[:, c], 5, 0), np.percentile(arr[:, c], 95, 0), color=colors[est], alpha=.12)
        for c in range(3):
            if c < 2: axs[r, c].set_yscale('log')
            axs[r, c].axvline(5, color='k', ls=':', lw=.7); axs[r, c].grid(alpha=.3)
            if r == 0: axs[r, c].set_title(['position error [m]', 'velocity error [m/s]', 'attitude error [deg]'][c], fontsize=10)
        axs[r, 0].set_ylabel(f'{label}\n(active {cfg[run]["active"]})', fontsize=8)
    for c in range(3): axs[-1, c].set_xlabel('time [s]')
    axs[0, 0].legend(fontsize=8, ncol=3, loc='lower right')
    fig.suptitle(f'{traj} ({DESC[traj]}): error per scenario, rule R1, seeds 200-229, median and 5-95 percentile', fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.98)); fig.savefig(OUT / f'scenario_error_{traj}.png', dpi=100); plt.close(fig)


if __name__ == '__main__':
    traj = sys.argv[1]
    gt_figure(traj); print('gt ok', traj)
    if '--noscen' not in sys.argv:
        scenario_figure(traj); print('scenarios ok', traj)
