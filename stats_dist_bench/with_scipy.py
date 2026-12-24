# The same calls as main.blood with scipy: python with_scipy.py quick|slow|fit
import sys, time, warnings; warnings.simplefilter('ignore')
import numpy as np
from scipy import stats as S
np.seterr(all='ignore')
def t(name, n, f):
    best = 1e99; spent = 0; k = 0
    while k < 3 or (spent < 0.02 and k < 500):
        a = time.perf_counter(); f(); d = time.perf_counter() - a; best = min(best, d); spent += d; k += 1
        if spent > 1: break
    print(name, n, '%.5f' % (best * 1e3), flush=True)
QUICK = [
    ('norm', ()),
    ('gamma', (2.5,)),
    ('beta', (2.0, 3.0)),
    ('t', (5.0,)),
    ('chi2', (4.0,)),
    ('f', (5.0, 9.0)),
    ('expon', ()),
    ('lognorm', (0.5,)),
    ('weibull_min', (1.5,)),
    ('genextreme', (0.1,)),
    ('exponnorm', (1.5,)),
    ('skewnorm', (4.0,)),
    ('truncnorm', (-1.0, 2.0)),
    ('vonmises', (3.0,)),
    ('invgauss', (0.7,)),
    ('johnsonsu', (2.5, 2.2)),
    ('nct', (14.0, 0.24)),
    ('ncx2', (21.0, 1.05)),
    ('binom', (50.0, 0.3)),
    ('poisson', (7.0,)),
    ('nbinom', (5.0, 0.4)),
    ('hypergeom', (200, 70, 40)),
    ('betabinom', (30, 2.0, 3.0)),
    ('skellam', (15.0, 8.0)),
    ('zipf', (3.0,)),
    ('nchypergeom_fisher', (140, 80, 60, 0.5)),
]
SLOW = [
    ('levy_stable', (1.8, -0.5)),
    ('studentized_range', (3.0, 10.0)),
    ('genhyperbolic', (0.5, 1.5, -0.5)),
    ('norminvgauss', (1.25, 0.5)),
    ('geninvgauss', (2.3, 1.5)),
    ('gausshyper', (1.4, 3.1, 2.5, 5.1)),
    ('kstwo', (100.0,)),
    ('ncf', (27.0, 27.0, 0.4)),
    ('dpareto_lognorm', (3.0, 1.2, 1.5, 2.0)),
    ('kappa4', (0.1, 0.1)),
    ('burr12', (10.0, 4.0)),
]
def row(name, s, n):
    D = getattr(S, name); d = D(*s); q = (np.arange(n) + 0.5) / n; x = d.ppf(q)
    whole = isinstance(D, S.rv_discrete)
    t(name+('.pmf' if whole else '.pdf'), n, lambda: (d.pmf if whole else d.pdf)(x))
    if not whole: t(name+'.logpdf', n, lambda: d.logpdf(x)); t(name+'.isf', n, lambda: d.isf(q)); t(name+'.nnlf', n, lambda: D.nnlf((*s, 0.0, 1.0), x))
    t(name+'.cdf', n, lambda: d.cdf(x)); t(name+'.sf', n, lambda: d.sf(x)); t(name+'.ppf', n, lambda: d.ppf(q))
    t(name+'.rvs', n, lambda: d.rvs(size=n, random_state=np.random.default_rng(1)))
    if n == 100:
        t(name+'.stats', 1, lambda: d.stats('mvsk'))
        if name != 'levy_stable': t(name+'.entropy', 1, lambda: d.entropy())
        if not whole: t(name+'.expect', 1, lambda: d.expect(lambda v: v))
part = sys.argv[1] if len(sys.argv) > 1 else 'quick'; only = sys.argv[2].split(',') if len(sys.argv) > 2 else None
for name, s in SLOW if part == 'slow' else QUICK:
    if only and name not in only: continue
    if part != 'fit':
        for n in ((1, 100) if part == 'slow' else (1, 100, 10000)): row(name, s, n)
    elif not isinstance(getattr(S, name), S.rv_discrete):
        for n in (100, 1000, 10000): x = 1 + 2 * getattr(S, name)(*s).rvs(size=n, random_state=np.random.default_rng(2)); t(name+'.fit', n, lambda: getattr(S, name).fit(x))
