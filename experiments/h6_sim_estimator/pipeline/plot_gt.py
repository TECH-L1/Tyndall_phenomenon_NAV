"""GT trajectory figure shared by all 16 scenarios (the trajectory is identical; only fog and active sources differ)."""
import sys, math
sys.path.insert(0, '.')
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import simdata as S

t, p, q, v = S.ground_truth()
R = [S.quat_xyzw_to_R(qi) for qi in q]
# yaw/pitch/roll (ZYX) of body->world
eul = np.array([[math.degrees(math.atan2(r[2, 1], r[2, 2])), math.degrees(-math.asin(max(-1, min(1, r[2, 0])))), math.degrees(math.atan2(r[1, 0], r[0, 0]))] for r in R])
src = S.sources()
cfg = S.runs()
fig = plt.figure(figsize=(14, 8))
ax = fig.add_subplot(2, 2, 1, projection='3d')
ax.plot(p[:, 0], p[:, 1], p[:, 2], 'k-', lw=2, label='camera path (GT)')
ax.scatter(*p[0], c='g', s=40, label='start'); ax.scatter(*p[-1], c='r', s=40, label='end')
cols = ['tab:red', 'tab:green', 'tab:blue', 'tab:gray']
for s, c in zip(src, cols):
    ax.scatter(*s['p'], c=c, s=60, marker='o')
    e = s['p'] + 1.3 * s['d']
    ax.plot([s['p'][0], e[0]], [s['p'][1], e[1]], [s['p'][2], e[2]], c=c, lw=1.5)
    ax.text(*s['p'], '  ' + s['id'], fontsize=7)
ax.set_xlabel('X forward [m]'); ax.set_ylabel('Y left [m]'); ax.set_zlabel('Z up [m]'); ax.set_title('3D GT path, light sources and beam axes (world frame)')
ax.legend(fontsize=7); ax.set_box_aspect((2.5, 1.5, 1))
ax2 = fig.add_subplot(2, 2, 2)
ax2.plot(p[:, 0], p[:, 1], 'k-'); 
for s, c in zip(src, cols):
    ax2.scatter(s['p'][0], s['p'][1], c=c, s=50); e = s['p'] + 1.3 * s['d']; ax2.plot([s['p'][0], e[0]], [s['p'][1], e[1]], c=c, lw=1.2); ax2.text(s['p'][0], s['p'][1], ' ' + s['id'][-2:], fontsize=7)
ax2.set_xlabel('X [m]'); ax2.set_ylabel('Y [m]'); ax2.set_title('top view'); ax2.axis('equal'); ax2.grid(alpha=.3)
ax3 = fig.add_subplot(4, 2, 5); ax3.plot(t, p[:, 0], label='x'); ax3.plot(t, p[:, 1], label='y'); ax3.plot(t, p[:, 2], label='z'); ax3.set_ylabel('position [m]'); ax3.legend(ncol=3, fontsize=7); ax3.grid(alpha=.3)
ax4 = fig.add_subplot(4, 2, 7); ax4.plot(t, v[:, 0], label='vx'); ax4.plot(t, v[:, 1], label='vy'); ax4.plot(t, v[:, 2], label='vz'); ax4.set_ylabel('velocity [m/s]'); ax4.set_xlabel('time [s]'); ax4.legend(ncol=3, fontsize=7); ax4.grid(alpha=.3)
ax5 = fig.add_subplot(2, 2, 4); ax5.plot(t, eul[:, 2], label='yaw'); ax5.plot(t, eul[:, 1], label='pitch'); ax5.plot(t, eul[:, 0], label='roll'); ax5.set_ylabel('attitude [deg] (ZYX)'); ax5.set_xlabel('time [s]'); ax5.legend(fontsize=7); ax5.grid(alpha=.3); ax5.set_title('attitude: yaw-only motion')
for a in (ax3, ax4, ax5):
    a.axvline(5, color='k', ls=':', lw=.8)
fig.suptitle('Simulation ground truth (identical for all 16 scenarios; dotted = end of 5 s static start)', fontsize=10)
fig.tight_layout(); fig.savefig('C:/2_sim_for_Tyndall/outputs/plots/gt_trajectory_pos_vel_att.png', dpi=130)
print('speed max', np.abs(v[:, 0]).max(), 'yaw end', eul[-1, 2], 'z range', p[:, 2].min(), p[:, 2].max())
print({r: cfg[r]['active'] for r in ('clear_all4', 'medium_pair_wide', 'medium_pair_narrow', 'medium_missing3', 'medium_off')})
