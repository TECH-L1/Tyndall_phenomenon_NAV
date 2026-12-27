import sys, math
import numpy as np
import scipy.io as sio
NOISE = 'C:/3_legaacy/26.03.24. 연무환경시뮬레이터데이터전달/26.03.24. 연무환경시뮬레이터데이터전달/MUSim-연무환경/Noise/'
g_s = np.asarray(sio.loadmat(NOISE + 'noise_gyro_4Hr_100Hz.mat')['Noise_gyro']).ravel() * np.pi / 180.0
a_s = np.asarray(sio.loadmat(NOISE + 'noise_acc_4Hr_100Hz.mat')['Noise_acc']).ravel() * 9.80665
n = 2000
nb = len(g_s) // n
print('series', len(g_s), 'blocks', nb)
print('gyro std rad/s', g_s.std(), 'deg/s', math.degrees(g_s.std()), 'acc std', a_s.std())
gb = g_s[:nb * n].reshape(nb, n); ab = a_s[:nb * n].reshape(nb, n)
dt = 0.01
# block statistics: 20 s mean of each block
print('20 s block mean |accel| median', np.median(np.abs(ab.mean(1))), 'p90', np.percentile(np.abs(ab.mean(1)), 90))
print('20 s block mean |gyro| median rad/s', np.median(np.abs(gb.mean(1))), 'deg/s', math.degrees(np.median(np.abs(gb.mean(1)))))
# mean of first 5 s vs mean of last 15 s
a_e = np.abs(ab[:, 500:].mean(1) - ab[:, :500].mean(1))
print('|mean(5..20s) - mean(0..5s)| accel median', np.median(a_e), 'p90', np.percentile(a_e, 90))
g_e = np.abs(gb[:, 500:].mean(1) - gb[:, :500].mean(1))
print('same, gyro median rad/s', np.median(g_e), 'deg/s', math.degrees(np.median(g_e)))

tau = np.arange(n) * dt + dt
win = slice(1000, 2000)  # t in [10, 20)


def pos_model(draw, zupt_est=True):
    # draw: 3 axes blocks (3, n)
    hat = draw[:, :500].mean(1, keepdims=True) if zupt_est else 0.0
    e = draw - hat
    e[:, :500] = 0.0                      # velocity held at zero during ZUPT
    v = np.cumsum(e, axis=1) * dt
    p = np.cumsum(v, axis=1) * dt
    return np.sqrt((p[:, win] ** 2).sum(0).mean())


rng = np.random.default_rng(1)
res = []
for k in range(2000):
    idx = rng.choice(nb, 3, replace=False)
    res.append(pos_model(ab[idx].copy()))
res = np.array(res)
print('B0 position RMSE model (accel only, ZUPT estimates pseudo-bias): median', np.median(res), 'p25', np.percentile(res, 25), 'p75', np.percentile(res, 75))

# closed form: constant error acceleration a_e after t=5: p = 0.5 a_e (t-5)^2 -> RMSE over t in [10,20]
tt = np.arange(10, 20, 0.01) - 5
k_const = np.sqrt(np.mean((0.5 * tt ** 2) ** 2))
print('closed-form factor sqrt(mean((0.5 tau^2)^2)) for tau 5..15 s =', k_const, ' => RMSE = ', k_const, '* a_e')
print('a_e needed for 1.95 m:', 1.95 / k_const)

# attitude model: yaw0 ~ N(0, 1 deg) never observed, roll/pitch reset at 5 s, gyro noise integrates
def att_model(draw, rng):
    yaw0 = rng.normal(0, math.radians(1.0))
    th = np.cumsum(draw, axis=1) * dt            # integrated gyro noise from t=0 (rad)
    roll = th[0] - th[0][499]                    # reset at t=5 s (observable via gravity/ZUPT)
    pitch = th[1] - th[1][499]
    yaw = yaw0 + th[2]
    ang = np.sqrt(roll ** 2 + pitch ** 2 + yaw ** 2)
    return math.degrees(np.sqrt(np.mean(ang[win] ** 2)))


rng = np.random.default_rng(2)
ra = []
for k in range(2000):
    idx = rng.choice(nb, 3, replace=False)
    ra.append(att_model(gb[idx], rng))
ra = np.array(ra)
print('B0 attitude RMSE model: median', np.median(ra), 'p25', np.percentile(ra, 25), 'p75', np.percentile(ra, 75))
# yaw only initial error: median of |N(0,1deg)| 1D and 3D chi
print('1 deg per axis initial: median 1-axis |e| =', 0.6745, 'deg; 3-axis norm median =', 1.538, 'deg')

# legacy model: constant bias (accel 0.01,0.015,0.02 ; gyro bias -2e-4,-1e-4,-3e-4) + white noise 0.02 / 0.001
ab_leg = np.array([0.01, 0.015, 0.02])
print('legacy accel bias norm', np.linalg.norm(ab_leg), 'gyro bias norm rad/s', np.linalg.norm([2e-4, 1e-4, 3e-4]))
# white noise only random walk contribution: p std = sig_a * sqrt(dt) * sqrt(tau^3/3)
sa, sg = 0.02, 0.001
for T in (15.0,):
    print('legacy white accel -> position std after 15 s per axis', sa * math.sqrt(dt) * math.sqrt(T ** 3 / 3), 'vel', sa * math.sqrt(dt) * math.sqrt(T))
    print('legacy gyro white -> angle std per axis after 15 s', math.degrees(sg * math.sqrt(dt) * math.sqrt(T)), 'deg')
print('legacy gyro bias drift 15 s deg', math.degrees(3e-4 * 15))
