"""Plots and a video for the post-hoc real-IMU-noise test (see run_imu_realnoise*.py). Display only; no estimator logic changes.
usage: python -I plot_imu_realnoise.py
Outputs (C:/2_sim_for_Tyndall/outputs/plots and /videos), readable names:
  imu_noise_real_vs_original_summary_all_trajectories.png
  imu_noise_real_vs_original_T4_error_vs_time.png
  T4_medium_2_close_sources_real_imu_noise_seed200_estimators_vs_truth.mp4"""
import json, pathlib, sys
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np
import cv2
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import simdata as S
import traj_ctx as C
import run_h7 as H
import run_h6b as R
import run_imu_realnoise as N

ROOT = pathlib.Path('C:/2_sim_for_Tyndall')
PLOTS = ROOT / 'outputs/plots'; VIDS = ROOT / 'outputs/videos'
RES = pathlib.Path(__file__).parents[1] / 'results_posthoc'
TR = ['T1', 'T2', 'T3', 'T4']
COL = {'B0': '#777777', 'B1': '#1f77b4', 'B2': '#d62728'}
LAB = {'B0': 'IMU only', 'B1': 'IMU + source points', 'B2': 'IMU + points + beam direction'}


def init(traj): C.set_trajectory(traj)


def trace(a):
    model, run, est, seed = a
    S.noisy_imu = N.real_noisy_imu if model == 'real' else N._ORIG
    t, gp, gq, gv = S.ground_truth(); gyro, acc = S.noisy_imu(1000 + seed)
    st = H.make_filter(np.random.default_rng(2000 + seed), gp[0], gq[0], 1.0); rng = np.random.default_rng(3000 + seed)
    P = np.zeros((S.N_FRAMES, 3)); pe = np.zeros(S.N_FRAMES); ae = np.zeros(S.N_FRAMES)
    for i in range(S.N_FRAMES):
        if i > 0:
            for k in range(5 * (i - 1), 5 * i): st.propagate(gyro[k], acc[k], S.DT_IMU)
        if i <= R.ZUPT_END_FRAME: st.zupt(R.ZUPT_SIGMA)
        if est in ('B1', 'B2'): H.frame_update(st, run, i, est == 'B2', rng, 'R1')
        P[i] = st.p; pe[i] = np.linalg.norm(st.p - gp[i]); ae[i] = S.attitude_error_deg(st.q, gq[i])
    return a, P, pe, ae


def summary_figure():
    rows = json.load(open(RES / 'imu_real_noise_est.json'))
    def med(t, m, run, e, k): return float(np.median([r[k] for r in rows if r['traj'] == t and r['model'] == m and r['run'] == run and r['est'] == e]))
    fig, ax = plt.subplots(1, 3, figsize=(17, 5.2))
    x = np.arange(4); w = 0.38
    cells = [('B0', 'medium_repeat2', 'IMU only'), ('B1', 'clear_all4', 'points, clear'), ('B1', 'low_all4', 'points, low haze'), ('B1', 'medium_repeat2', 'points, medium haze')]
    for j, (e, run, lab) in enumerate(cells):
        for k, (m, hatch) in enumerate((('orig', ''), ('real', '//'))):
            v = [med(t, m, run, e, 'pos_rmse') for t in TR]
            ax[0].bar(x + (j - 1.5) * 0.2 + (k - 0.5) * 0.09, v, 0.09, color=plt.cm.tab10(j), hatch=hatch, edgecolor='k', lw=.4, label=f'{lab} ({"measured" if m == "real" else "original"} noise)')
    ax[0].set_yscale('log'); ax[0].set_xticks(x); ax[0].set_xticklabels(TR); ax[0].set_ylabel('median position RMSE, 10-20 s [m]'); ax[0].set_title('Position: source points vs IMU only'); ax[0].grid(alpha=.3, which='both'); ax[0].set_ylim(1e-3, 80); ax[0].legend(fontsize=6, ncol=2, loc='upper right')
    for k, (m, mk) in enumerate((('orig', 'o'), ('real', 's'))):
        for run, ls in (('medium_pair_wide', '-'), ('medium_pair_narrow', '--')):
            ax[1].plot(TR, [med(t, m, run, 'B2', 'att_rmse') / med(t, m, run, 'B1', 'att_rmse') for t in TR], ls=ls, marker=mk, color=['tab:blue', 'tab:red'][k], label=f'{run.replace("medium_", "").replace("_", " ")}, {"measured" if m == "real" else "original"} noise')
    ax[1].axhline(0.5, color='k', ls=':', lw=.8); ax[1].set_ylabel('attitude RMSE ratio, beam / points only (lower = beam helps)'); ax[1].set_title('Beam gain, 2 sources, medium haze'); ax[1].grid(alpha=.3); ax[1].legend(fontsize=7); ax[1].set_ylim(0, 0.6)
    for k, m in enumerate(('orig', 'real')):
        v = [100 * med(t, m, 'medium_repeat2', 'B1', 'pos_rmse') / med(t, m, 'medium_repeat2', 'B0', 'pos_rmse') for t in TR]
        ax[2].bar(x + (k - 0.5) * 0.38, v, 0.38, color=['tab:blue', 'tab:red'][k], label=f'{"measured" if m == "real" else "original"} noise')
    ax[2].set_xticks(x); ax[2].set_xticklabels(TR); ax[2].set_ylabel('points-only position RMSE as % of IMU only'); ax[2].set_title('Medium haze, 4 sources'); ax[2].grid(alpha=.3); ax[2].legend(fontsize=8)
    fig.suptitle('Original IMU noise model vs measured ADIS16448 noise (post hoc, seeds 200-229, rule R1)', fontsize=11)
    fig.tight_layout(); fig.savefig(PLOTS / 'imu_noise_real_vs_original_summary_all_trajectories.png', dpi=110); plt.close(fig)


def timeseries_figure(res):
    tt = np.arange(S.N_FRAMES) / S.FPS
    SC = [('medium_repeat2', 'B0', 'IMU only'), ('clear_all4', 'B1', 'points, clear, 4 sources'), ('medium_repeat2', 'B1', 'points, medium haze, 4 sources'),
          ('medium_pair_narrow', 'B1', 'points, medium haze, 2 close sources'), ('medium_pair_narrow', 'B2', 'points + beam, medium haze, 2 close sources')]
    fig, axs = plt.subplots(len(SC), 4, figsize=(18, 3.0 * len(SC)), sharex=True)
    for r, (run, est, lab) in enumerate(SC):
        for c, (m, k) in enumerate((('orig', 'pos'), ('real', 'pos'), ('orig', 'att'), ('real', 'att'))):
            arr = np.array([(pe if k == 'pos' else ae) for (a, P, pe, ae) in res if a[0] == m and a[1] == run and a[2] == est])
            ax = axs[r, c]; ax.plot(tt, np.median(arr, 0), color=COL[est], lw=1.4); ax.fill_between(tt, np.percentile(arr, 5, 0), np.percentile(arr, 95, 0), color=COL[est], alpha=.15)
            if k == 'pos': ax.set_yscale('log')
            ax.axvline(5, color='k', ls=':', lw=.7); ax.grid(alpha=.3, which='both')
            if r == 0: ax.set_title(f'{"position error [m]" if k == "pos" else "attitude error [deg]"}\n{"measured ADIS16448 noise" if m == "real" else "original noise model"}', fontsize=9)
        axs[r, 0].set_ylabel(lab, fontsize=8)
    for c in range(4): axs[-1, c].set_xlabel('time [s]')
    fig.suptitle('T4 (6-DoF): error vs time, median and 5-95 percentile of 30 seeds (200-229), original vs measured IMU noise', fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.98)); fig.savefig(PLOTS / 'imu_noise_real_vs_original_T4_error_vs_time.png', dpi=100); plt.close(fig)


def video(traces):
    t, gp, gq, gv = S.ground_truth(); src = S.sources()
    img_dir = ROOT / 'outputs_traj/T4/medium_pair_narrow/left'
    out = VIDS / 'T4_medium_2_close_sources_real_imu_noise_seed200_estimators_vs_truth.mp4'
    vw = cv2.VideoWriter(str(out), cv2.VideoWriter_fourcc(*'mp4v'), 20, (1280, 720))
    tt = np.arange(S.N_FRAMES) / S.FPS
    fig = plt.figure(figsize=(6.4, 7.2), dpi=100); canvas = fig.canvas
    a1 = fig.add_axes([0.11, 0.57, 0.85, 0.38]); a2 = fig.add_axes([0.11, 0.08, 0.85, 0.40])
    allp = np.vstack([gp] + [v[0] for v in traces.values()])
    for i in range(S.N_FRAMES):
        for a in (a1, a2): a.clear()
        a1.plot(gp[:, 0], gp[:, 1], color='k', lw=1, alpha=.35); a1.plot(gp[:i + 1, 0], gp[:i + 1, 1], 'k-', lw=2, label='ground truth')
        for s_, cc in zip(src[:2], ['tab:red', 'tab:green']): a1.scatter(s_['p'][0], s_['p'][1], c=cc, s=40)
        for e, (P, pe) in traces.items():
            a1.plot(P[:i + 1, 0], P[:i + 1, 1], color=COL[e], lw=1.4, label=LAB[e]); a1.scatter(P[i, 0], P[i, 1], color=COL[e], s=18)
            a2.plot(tt[:i + 1], pe[:i + 1], color=COL[e], lw=1.4)
        a1.set_xlim(allp[:, 0].min() - .2, allp[:, 0].max() + .2); a1.set_ylim(allp[:, 1].min() - .2, allp[:, 1].max() + .2); a1.set_title('top view (x forward, y left) [m]', fontsize=9); a1.grid(alpha=.3); a1.legend(fontsize=6, loc='best')
        a2.set_yscale('log'); a2.set_xlim(0, 20); a2.set_ylim(1e-3, 10); a2.set_xlabel('time [s]'); a2.set_ylabel('position error [m]', fontsize=8); a2.grid(alpha=.3, which='both'); a2.axvline(10, color='k', ls=':', lw=.7)
        canvas.draw(); plot = np.asarray(canvas.buffer_rgba())[:, :, :3][:, :, ::-1]
        im = cv2.imread(str(img_dir / f'{i:06d}.png')); im = np.clip(im.astype(np.float32) * 4, 0, 255).astype(np.uint8); im = cv2.resize(im, (640, 400))
        panel = np.zeros((720, 640, 3), np.uint8); panel[:400] = im
        cv2.putText(panel, f'left camera, display gain x4   t = {i / 20:.2f} s', (8, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
        y = 430
        for e, (P, pe) in traces.items():
            cv2.putText(panel, f'{LAB[e]}: pos err {pe[i]:.3f} m', (8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, tuple(int(COL[e][j:j + 2], 16) for j in (5, 3, 1)), 1); y += 24
        cv2.putText(panel, 'T4, medium haze, 2 close sources, measured ADIS16448 noise, seed 200', (8, 520), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (200, 200, 200), 1)
        cv2.putText(panel, 'one seed for illustration; medians over 30 seeds are in the plots', (8, 542), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (200, 200, 200), 1)
        vw.write(np.hstack([panel, plot]))
    vw.release()


if __name__ == '__main__':
    summary_figure(); print('summary ok')
    jobs = [(m, run, e, s) for m in ('orig', 'real') for run, e in (('medium_repeat2', 'B0'), ('clear_all4', 'B1'), ('medium_repeat2', 'B1'), ('medium_pair_narrow', 'B1'), ('medium_pair_narrow', 'B2')) for s in range(200, 230)]
    with Pool(6, initializer=init, initargs=('T4',)) as p:
        res = p.map(trace, jobs, chunksize=5)
    timeseries_figure(res); print('timeseries ok')
    C.set_trajectory('T4')
    traces = {}
    for a, P, pe, ae in res:
        if a[0] == 'real' and a[3] == 200:
            if a[1] == 'medium_repeat2' and a[2] == 'B0': traces['B0'] = (P, pe)
            if a[1] == 'medium_pair_narrow' and a[2] in ('B1', 'B2'): traces[a[2]] = (P, pe)
    video({k: traces[k] for k in ('B0', 'B1', 'B2')}); print('video ok')
