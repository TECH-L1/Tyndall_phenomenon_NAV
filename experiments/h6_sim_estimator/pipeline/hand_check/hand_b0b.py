import math
import numpy as np
import scipy.io as sio
NOISE = 'C:/3_legaacy/26.03.24. 연무환경시뮬레이터데이터전달/26.03.24. 연무환경시뮬레이터데이터전달/MUSim-연무환경/Noise/'
g_s = np.asarray(sio.loadmat(NOISE + 'noise_gyro_4Hr_100Hz.mat')['Noise_gyro']).ravel() * np.pi / 180.0
a_s = np.asarray(sio.loadmat(NOISE + 'noise_acc_4Hr_100Hz.mat')['Noise_acc']).ravel() * 9.80665
n = 2000; nb = len(g_s) // n
gb = g_s[:nb * n].reshape(nb, n); ab = a_s[:nb * n].reshape(nb, n)
dt = 0.01; G = 9.80665
win = slice(1000, 2000)
rng = np.random.default_rng(3)


def pos_from_tilt(gx, gy, bias_removal):
    # tilt angle (roll about x, pitch about y) from integrated gyro noise, reset at t=5 s
    out = []
    for gr in (gx, gy):
        w = gr.copy()
        if bias_removal:
            w = w - w[:500].mean()
        w[:500] = 0.0
        th = np.cumsum(w) * dt
        a = G * th                           # horizontal accel error from tilt (sign irrelevant for RMS)
        v = np.cumsum(a) * dt
        p = np.cumsum(v) * dt
        out.append(p)
    p = np.sqrt(out[0] ** 2 + out[1] ** 2)
    return math.sqrt(np.mean(p[win] ** 2))


for br in (False, True):
    r = []
    for k in range(3000):
        idx = rng.choice(nb, 3, replace=False)
        r.append(pos_from_tilt(gb[idx[0]], gb[idx[1]], br))
    r = np.array(r)
    print('hand model: gyro noise -> tilt -> g*tilt; bias removed from first 5 s =', br, ' RMSE median %.3f  p25 %.3f p75 %.3f' % (np.median(r), np.percentile(r, 25), np.percentile(r, 75)))

# closed form for white angle random walk only
N = 0.00731 * math.sqrt(dt)    # rad/sqrt(s) per axis (sample std 7.31e-3 rad/s at 100 Hz)
tau = np.arange(10, 20, 0.01) - 5.0
var = (G * N) ** 2 * tau ** 5 / 20.0 * 2.0   # two horizontal axes
print('ARW only closed form: sigma_p(tau=15 s) per axis', G * N * 15 ** 2.5 / math.sqrt(20), ' window RMSE (3D horizontal)', math.sqrt(np.mean(var)))
# constant gyro bias w_b: p = g*w_b*tau^3/6
for wb in (0.0003, 0.0004339929589476654):
    kk = np.sqrt(np.mean((G * wb * tau ** 3 / 6) ** 2))
    print('constant gyro bias', wb, 'rad/s -> window RMSE per axis', kk)
print('median |block mean gyro| (20 s)', np.median(np.abs(gb.mean(1))))
print('median |first-5 s mean gyro|', np.median(np.abs(gb[:, :500].mean(1))), ' median |mean 5-20 s|', np.median(np.abs(gb[:, 500:].mean(1))))
# ARW check from series: std of 1 s sums
print('angle random walk check: std of (sum over 100 samples)*dt =', np.std(gb[:, :1000].reshape(nb, 10, 100).sum(2) * dt), ' vs N*sqrt(1 s) =', N)
