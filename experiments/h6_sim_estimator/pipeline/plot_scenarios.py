"""Per-scenario error time series (position, velocity, attitude) for B0/B1/B2, median and 5-95 percentile over 30 seeds (H6b, rule R0)."""
import sys, pathlib
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np
import run_h7 as H, run_h6b as R, simdata as S

SC = [('clear_all4', 'clear, 4 sources'), ('low_all4', 'low haze, 4 sources'), ('medium_repeat2', 'medium haze, 4 sources'),
      ('high_all4', 'high haze, 4 sources'), ('medium_pair_wide', 'medium haze, 2 wide sources'),
      ('medium_pair_narrow', 'medium haze, 2 close sources'), ('medium_missing3', 'medium haze, 3 sources'), ('medium_off', 'medium haze, all sources off')]


def job(a):
    run, est, seed = a
    t, gp, gq, gv = S.ground_truth()
    gyro, acc = S.noisy_imu(1000 + seed)
    st = H.make_filter(np.random.default_rng(2000 + seed), gp[0], gq[0], 1.0)
    rng = np.random.default_rng(3000 + seed)
    pe = np.zeros(S.N_FRAMES); ve = np.zeros(S.N_FRAMES); ae = np.zeros(S.N_FRAMES)
    for i in range(S.N_FRAMES):
        if i > 0:
            for k in range(5 * (i - 1), 5 * i):
                st.propagate(gyro[k], acc[k], S.DT_IMU)
        if i <= R.ZUPT_END_FRAME:
            st.zupt(R.ZUPT_SIGMA)
        if est in ('B1', 'B2'):
            H.frame_update(st, run, i, est == 'B2', rng, 'R0')
        pe[i] = np.linalg.norm(st.p - gp[i]); ve[i] = np.linalg.norm(st.v - gv[i]); ae[i] = S.attitude_error_deg(st.q, gq[i])
    return run, est, seed, pe, ve, ae


if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    jobs = [('medium_off', 'B0', s) for s in range(30)] + [(r, e, s) for r, _ in SC if r != 'medium_off' for e in ('B1', 'B2') for s in range(30)]
    with Pool(6) as p:
        res = p.map(job, jobs, chunksize=3)
    store = {}
    for run, est, seed, pe, ve, ae in res:
        store.setdefault((run, est), []).append((pe, ve, ae))
    tt = np.arange(400) / 20
    cfg = S.runs()
    fig, axs = plt.subplots(len(SC), 3, figsize=(15, 3.0 * len(SC)), sharex=True)
    names = ['position error [m]', 'velocity error [m/s]', 'attitude error [deg]']
    colors = {'B0': '#777777', 'B1': '#1f77b4', 'B2': '#d62728'}
    for r, (run, label) in enumerate(SC):
        for est in ('B0', 'B1', 'B2'):
            key = ('medium_off', 'B0') if est == 'B0' else (run, est)
            if run == 'medium_off' and est != 'B0':
                key = ('medium_off', 'B0')   # sources off: B1/B2 reduce to B0 (0 accepted updates, verified)
            arr = np.array(store[key])  # (30, 3, 400)
            for c in range(3):
                m = np.median(arr[:, c], 0); lo, hi = np.percentile(arr[:, c], 5, 0), np.percentile(arr[:, c], 95, 0)
                ax = axs[r, c]
                ax.plot(tt, m, color=colors[est], lw=1.3, label=est if r == 0 and c == 0 else None)
                ax.fill_between(tt, lo, hi, color=colors[est], alpha=0.12)
        for c in range(3):
            ax = axs[r, c]
            if c < 2: ax.set_yscale('log')
            ax.axvline(5, color='k', ls=':', lw=.7); ax.grid(alpha=.3)
            if r == 0: ax.set_title(names[c], fontsize=10)
        axs[r, 0].set_ylabel(f'{label}\n(active {cfg[run]["active"]})', fontsize=8)
    for c in range(3): axs[-1, c].set_xlabel('time [s]')
    axs[0, 0].legend(fontsize=8, ncol=3, loc='lower right')
    fig.suptitle('Estimation error per scenario: median and 5-95 percentile over 30 seeds (same GT trajectory in every scenario)', fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.98)); fig.savefig('C:/2_sim_for_Tyndall/outputs/plots/scenario_error_pos_vel_att.png', dpi=100)
    print('ok')
