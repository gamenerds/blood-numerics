# The shape of a distribution

For whoever builds on it while the package grows. Removed at the end.

```blood
let d = stats.gamma(2.5).scaled(0.0, 3.0)     // stats.Continuous: loc, scale
d.cdf(1.96)                                   // pdf logpdf cdf logcdf sf logsf ppf isf: f64 -> f64
d.mean()                                      // var std skew kurtosis median entropy
let s = d.stats()                             // DistStats { mean, var, skew, kurtosis }
let (a, b) = d.support()                      // d.interval(0.95) too
d.moment(3)                                   // about 0
d.expect({ x => x * x }, stats.Expect { lb: .Some(0.0) })
d.nnlf(data)                                  // negative log-likelihood of a [f64]
let k = stats.binom(10.0, 0.3).moved(2.0)     // stats.Discrete: pmf logpmf in place of pdf logpdf, loc only
stats.continuous("gamma", [2.5])              // Option<Continuous>, by SciPy's name; stats.discrete(..) as well
```

* `Continuous` and `Discrete` are structs of numbers: `family` (an enum), `shapes` (SciPy's order), `loc`, `scale`. Keep them, clone them, pass them
  as `d: stats.Continuous`. All parameters are `f64`, whole ones too.
* Parameters that are not allowed give nan in every answer, as in SciPy. Nothing traps on data.
* One number in, one number out: `a.map { x => d.cdf(x) }` for an array.
* Planned: `d.rvs(n, mut g)` gives a `Vec<f64>` for `g` a `nprand.Generator` or a `nprand.RandomState`; `stats.norm().fit(data, stats.Fit {..})`
  starts from the family and gives parameters in the order shapes, loc, scale.
* Inside: a family is one function `gamma_law(ask: Ask, s: [f64; 4], x: f64) -> Option<f64>` that answers what it has a formula for;
  `Continuous.law` finds the rest by quadrature, roots and differences, the way SciPy does.
