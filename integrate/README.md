# integrate

Integrals of functions and of samples, sums, and differential equations, as `scipy.integrate` has them. Works on [`nd`](../nd) arrays and plain lists.

```blood
let area = integrate.quad({ x => std.f64.exp(-x * x) }, -std.f64.INFINITY, std.f64.INFINITY)
// area.value is the root of pi, area.error what it may be off by

let swing = integrate.solve_ivp({ _, y, out =>
    out[0] = y[1]
    out[1] = -std.f64.sin(y[0])
}, (0.0, 10.0), [1.0, 0.0], integrate.Ivp { rtol: [1e-8], atol: [1e-10] })

// y'' = -y with y(0) = 0 and y(1) = 1
let r = integrate.solve_bvp({ _, y, _, out =>
    out[0] = y[1]
    out[1] = -y[0]
}, { a, b, _, out =>
    out[0] = a[0]
    out[1] = b[0] - 1.0
}, [0.0, 0.5, 1.0], [[0.0, 1.0], [0.5, 1.0], [1.0, 1.0]])
```

| | |
| --- | --- |
| Functions | `quad` with all weights, `quad_complex`, `dblquad`, `tplquad`, `nquad`, `quad_vec`, `cubature`, `tanhsinh`, `fixed_quad`, `qmc_quad`, `nsum`, `lebedev_rule` |
| Samples | `trapezoid`, `simpson`, `romb`, `cumulative_trapezoid`, `cumulative_simpson`, `newton_cotes` |
| Initial values | `solve_ivp` and `OdeSolver` with RK23, RK45, DOP853, Radau, BDF and LSODA; `odeint`; `Ode` with VODE, ZVODE, LSODA, DOPRI5 and DOP853 |
| Boundary values | `solve_bvp` |

## What differs

- A function writes its results into `out`. A solver does not keep the function: `OdeSolver.step` and `Ode.integrate` take it anew each time.
- Functions with derivatives or events have names of their own: `solve_ivp_with`, `solve_bvp_with`, `odeint_with`, `Ode.integrate_with`. `quad_vec_by` takes a norm.
- `y[k]` of a result is the state at one point. scipy's arrays are the other way round.
- Complex unknowns are pairs, a real part and an imaginary part in turn, with `complex: true`. That is also `complex_ode`.
- `tanhsinh` and `nsum` take one integral or one sum a call.
- `nfev` of `nsum` is one less: scipy calls the function once more to learn its type.
- An `rtol` below 100 times the rounding error is raised, and so is `tol` of `solve_bvp`, without a warning.
- A banded matrix of derivatives has `lband + uband + 1` rows for all solvers.
- An event whose zero cannot be found between two steps is put at the nearer end. scipy raises an error.
- `Ode.step` and `Ode.relax` work for LSODA too. `Ode.successful` tells about the last call.
- `odeint` gives zeros in its `info` for times equal to the first one, where scipy shows memory that was never written.
- A function that gives `nan`, and a pole that LSODA cannot pass, end `solve_ivp` with `.Failed`. scipy never ends, or says that it reached the end.
- `min_step` of LSODA is respected. scipy reads it and does not use it.
- `solve_bvp` takes one point a call. Its linear systems are solved interval by interval, not with a general sparse solver.

## How it was checked

The problems of scipy 1.18.1's own tests, and more, were written down by name on both sides, and the answers compared: values, errors, counts, states and messages.

| | Calls | Same | Differs, judged for this package |
| --- | --- | --- | --- |
| From scipy's tests | 2,384 | 2,358 | 26 |
| More cases | 4,303 | 4,119 | 184 |

The 210 come from mistakes in scipy: a saved matrix one place off in VODE, a diagonal in ZVODE, a norm and `min_step` in LSODA, the step after a refused one in DOP853, two in `solve_bvp`, and three in `quad`. For those of the solvers, scipy was built with the mistake put right, and then the answers agree.

Steps and errors of a solver hang on rounding errors. How far scipy's own answers move when each value of the function gets another rounding error was measured for each case, and ten times that is allowed. 738 of the calls are kept as tests in [`integrate_check`](../integrate_check).

## What is not here

`cache_size` and `workers` of `quad_vec`, the lengths of work arrays in the `info` of `odeint`, printing, `float32`, arrays of objects, array API backends, and the old names `quadpack`, `odepack`, `vode`, `dop` and `lsoda`.

## Speed

Milliseconds, the best of some runs, one core, Apple Silicon. The functions of scipy's side are Python with numpy.

| | Blood | scipy |
| --- | --- | --- |
| `trapezoid`, 1,000 / 30,000 / 1,000,000 | 0.0008 / 0.033 / 1.1 | 0.0034 / 0.031 / 0.94 |
| `simpson` | 0.0005 / 0.022 / 0.76 | 0.0059 / 0.037 / 0.68 |
| `romb` | 0.0007 / 0.024 / 0.81 | 0.022 / 0.049 / 0.35 |
| `cumulative_simpson` | 0.0015 / 0.081 / 3.0 | 0.025 / 0.35 / 9.9 |
| `quad` | 0.002 | 0.014 |
| `quad_vec`, 1 / 100 / 10,000 numbers | 0.0009 / 0.011 / 3.5 | 0.29 / 0.42 / 18 |
| `cubature` | 0.006 / 0.044 / 4.6 | 0.14 / 0.33 / 19 |
| RK45, 10 / 100 / 1,000 unknowns | 0.026 / 0.085 / 0.75 | 2.2 / 2.2 / 4.8 |
| Radau | 0.030 / 1.3 / 231 | 1.4 / 3.6 / 246 |
| BDF | 0.026 / 0.80 / 173 | 1.8 / 2.9 / 69 |
| BDF, sparse | 0.027 / 0.16 / 1.3 | 2.5 / 2.5 / 5.9 |
| LSODA | 0.020 / 0.51 / 104 | 0.58 / 2.4 / 52 |
| `Ode`, VODE | 0.051 / 1.6 / 371 | 0.77 / 3.9 / 148 |
| `solve_bvp`, 10 / 100 / 1,000 points | 0.007 / 0.068 / 0.75 | 0.30 / 0.37 / 1.4 |

BDF, LSODA and VODE with a full matrix of 1,000 unknowns take two to three times as long as scipy, on a busy machine up to 3.7 times. Nearly all of it is the factoring of the matrix, where LAPACK is about five times as fast as `linalg`. With `jac_sparsity`, or with `lband` and `uband`, that goes away.
