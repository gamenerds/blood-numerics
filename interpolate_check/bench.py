"""The same work as bench.blood with SciPy, on one core: OMP_NUM_THREADS=1 python bench.py PART"""
import sys, time, warnings
import numpy as np
from scipy import interpolate as I
warnings.simplefilter('ignore')
def timed(name, n, f):
    best = np.inf; runs = 0; start = time.perf_counter()
    while runs < 3 or time.perf_counter()-start < .3 and runs < 2000:
        t = time.perf_counter(); f(); best = min(best, time.perf_counter()-t); runs += 1
    print(name, n, best*1e3, sep='\t', file=sys.stderr)
def scatter(n, by): v = (np.arange(n)+1.)*by; return v-np.floor(v)
def uneven(n): i = np.arange(float(n)); return i+.3*np.sin(i)
def waves(x): return np.sin(x*.21)+.1*np.cos(x*7.)
part = int(sys.argv[1])
A, B = 0.754877666, 0.569840291
for n in (100, 10000, 1000000) if part == 1 else ():
    x = uneven(n); y = waves(x)
    timed('CubicSpline', n, lambda: I.CubicSpline(x, y)); timed('PchipInterpolator', n, lambda: I.PchipInterpolator(x, y)); timed('Akima1DInterpolator', n, lambda: I.Akima1DInterpolator(x, y)); timed('make_interp_spline', n, lambda: I.make_interp_spline(x, y))
    knots = uneven(1000); own = waves(knots); at = scatter(n, A)*998.
    p = I.CubicSpline(knots, own); timed('PPoly at 1000 knots', n, lambda: p(at)); b = I.make_interp_spline(knots, own); timed('BSpline at 1000 knots', n, lambda: b(at))
    l = I.interp1d(knots, own); timed('interp1d linear at 1000 points', n, lambda: l(at))
    small = scatter(n, A)*14.; k = I.KroghInterpolator(uneven(15), waves(uneven(15))); timed('KroghInterpolator at 15 points', n, lambda: k(small)); c = I.BarycentricInterpolator(uneven(15), waves(uneven(15))); timed('BarycentricInterpolator at 15 points', n, lambda: c(small))
    a1, b1 = scatter(n, A)*99., scatter(n, B)*99.; places = np.stack([a1, b1], 1); side = np.arange(100.); z = waves(uneven(10000)).reshape(100, 100)
    r = I.RegularGridInterpolator((side, side), z); timed('RegularGridInterpolator linear, 100 x 100', n, lambda: r(places)); q = I.RectBivariateSpline(side, side, z); timed('RectBivariateSpline.ev, 100 x 100', n, lambda: q.ev(a1, b1))
for n in (100, 1000, 10000) if part == 2 else ():
    x = uneven(n); y = waves(x); s = n*.01
    timed('make_smoothing_spline', n, lambda: I.make_smoothing_spline(x, y))
    if n < 10000: timed('make_splrep, s = n / 100', n, lambda: I.make_splrep(x, y, s=s))
    timed('splrep, s = n / 100', n, lambda: I.splrep(x, y, s=s)); timed('splrep, s = 0', n, lambda: I.splrep(x, y))
    t = np.r_[(x[0],)*4, x[5:n-5:5]+.1, (x[-1],)*4]; timed('make_lsq_spline', n, lambda: I.make_lsq_spline(x, y, t))
    u = scatter(n, A)*2.; v = np.tanh(5.*(u-1.)); timed('AAA', n, lambda: I.AAA(u, v))
    a, b = scatter(n, A), scatter(n, B); h = np.sin(6*a)*np.cos(5*b); points = np.stack([a, b], 1); at = np.stack([scatter(n, .618033989), scatter(n, .414213562)], 1)
    for m in ('nearest', 'linear', 'cubic'): timed('griddata '+m, n, lambda: I.griddata(points, h, at, method=m))
    timed('RBFInterpolator, 20 neighbours', n, lambda: I.RBFInterpolator(points, h, neighbors=20)(at))
for n in (100, 500, 2000) if part == 3 else ():
    a, b = scatter(n, A), scatter(n, B); h = np.sin(6*a)*np.cos(5*b); points = np.stack([a, b], 1); at = np.stack([scatter(n, .618033989), scatter(n, .414213562)], 1)
    timed('RBFInterpolator', n, lambda: I.RBFInterpolator(points, h)(at)); timed('Rbf', n, lambda: I.Rbf(a, b, h)(at[:, 0], at[:, 1])); timed('SmoothBivariateSpline, s = n / 100', n, lambda: I.SmoothBivariateSpline(a, b, h, s=n*.01))
for n in (20, 100, 500) if part == 4 else ():
    x = uneven(n); z = waves(uneven(n*n)).reshape(n, n)
    timed('RectBivariateSpline, n x n', n, lambda: I.RectBivariateSpline(x, x, z)); timed('RectBivariateSpline, n x n, s = n', n, lambda: I.RectBivariateSpline(x, x, z, s=n))
    at = np.stack([scatter(1000, A), scatter(1000, B)], 1)*(n-1.5); timed('RegularGridInterpolator cubic, n x n', n, lambda: I.RegularGridInterpolator((x, x), z, method='cubic')(at))
