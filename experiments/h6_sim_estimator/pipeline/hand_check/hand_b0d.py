import math
import numpy as np
import scipy.io as sio
NOISE = 'C:/3_legaacy/26.03.24. 연무환경시뮬레이터데이터전달/26.03.24. 연무환경시뮬레이터데이터전달/MUSim-연무환경/Noise/'
a_s = np.asarray(sio.loadmat(NOISE + 'noise_acc_4Hr_100Hz.mat')['Noise_acc']).ravel() * 9.80665
n = 2000; nb = len(a_s) // n
ab = a_s[:nb * n].reshape(nb, n)
dt = 0.01; win = slice(1000, 2000)
rng = np.random.default_rng(5)


def model(draw, f, horiz_only=False):
    hat = f * draw[:, :500].mean(1, keepdims=True)
    e = draw - hat
    e[:, :500] = 0.0
    v = np.cumsum(e, axis=1) * dt
    p = np.cumsum(v, axis=1) * dt
    ax = (0, 1, 2) if not horiz_only else (0, 1)
    return math.sqrt((p[list(ax)][:, win] ** 2).sum(0).mean())


for f in (0.0, 0.5, 0.9, 1.0):
    r = []
    for k in range(2000):
        idx = rng.choice(nb, 3, replace=False)
        r.append(model(ab[idx].copy(), f))
    r = np.array(r)
    print('accel-only model, removal fraction f=%.1f: median %.3f m (p25 %.3f p75 %.3f)' % (f, np.median(r), np.percentile(r, 25), np.percentile(r, 75)))
# closed form constants
tt = np.arange(10, 20, 0.01) - 5
print('const-accel factor', np.sqrt(np.mean((0.5 * tt ** 2) ** 2)))
