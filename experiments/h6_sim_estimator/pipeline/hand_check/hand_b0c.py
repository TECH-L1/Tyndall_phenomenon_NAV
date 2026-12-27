import math
import numpy as np
import scipy.io as sio
NOISE = 'C:/3_legaacy/26.03.24. 연무환경시뮬레이터데이터전달/26.03.24. 연무환경시뮬레이터데이터전달/MUSim-연무환경/Noise/'
g_s = np.asarray(sio.loadmat(NOISE + 'noise_gyro_4Hr_100Hz.mat')['Noise_gyro']).ravel() * np.pi / 180.0
n = 2000; nb = len(g_s) // n
gb = g_s[:nb * n].reshape(nb, n)
dt = 0.01; win = slice(1000, 2000)
rng = np.random.default_rng(11)
res = {}
for variant in ('A: yaw0 only', 'B: +gyro drift, roll/pitch reset+bias removed at 5 s', 'C: B but no bias removal'):
    out = []
    for k in range(3000):
        idx = rng.choice(nb, 3, replace=False)
        yaw0 = rng.normal(0, math.radians(1.0))
        if variant.startswith('A'):
            ang = np.full(n, abs(yaw0))
        else:
            gx, gy, gz = gb[idx[0]].copy(), gb[idx[1]].copy(), gb[idx[2]].copy()
            if variant.startswith('B'):
                gx -= gx[:500].mean(); gy -= gy[:500].mean()
            gx[:500] = 0; gy[:500] = 0
            roll = np.cumsum(gx) * dt; pitch = np.cumsum(gy) * dt
            yaw = yaw0 + np.cumsum(gz) * dt
            ang = np.sqrt(roll ** 2 + pitch ** 2 + yaw ** 2)
        out.append(math.degrees(math.sqrt(np.mean(ang[win] ** 2))))
    out = np.array(out)
    print(variant, 'median %.3f deg  p25 %.3f p75 %.3f' % (np.median(out), np.percentile(out, 25), np.percentile(out, 75)))
print('median |yaw0| for N(0,1deg):', 0.6745)
# yaw drift contribution at t=20 s from ARW and bias
N = 0.00731 * math.sqrt(dt)
print('ARW angle sigma at 20 s per axis deg', math.degrees(N * math.sqrt(20)))
print('block-mean gyro 20 s median rad/s -> drift deg at 20 s', math.degrees(0.000434 * 20))
