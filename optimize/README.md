# optimize

Minima, roots, fits and equations, as `scipy.optimize` has them.

```blood
let low = optimize.minimize_jac([-1.2, 1.0], { x => optimize.rosen(x) }, { x => optimize.rosen_der(x) })
let most = optimize.linear_constraint(nd.array([1, 2], [1.0f64, 1.0]), ub: [3.0])
let best = optimize.minimize_jac([2.0, 0.0], { x => valley(x) }, { x => slope(x) }, optimize.Minimize {
    lb: [0.0, 0.0], ub: [3.0, 3.0], constraints: [most],
})
let half = optimize.brentq(0.0, 2.0, { x => x * x - 2.0 })?
let meet = optimize.root([2.0, 0.5], { x => circle(x) })?
let fit = optimize.curve_fit(xs, ys, [1.0, 1.0], { (x, p) -> f64 => p[0] * std.f64.exp(-p[1] * x) })?
```

A result has SciPy's fields: `low.x`, `low.fun`, `low.nfev`, `low.status`, `low.message`. A search that does not get there says so in `success`; only data that cannot be worked with fails.

- One number: `bisect`, `brentq`, `brenth`, `ridder`, `toms748`, `newton`, `root_scalar`, `fixed_point`, `minimize_scalar`, `brent`, `golden`, `fminbound`, `bracket`, `find_root`, `find_minimum`, `bracket_root`, `bracket_minimum`.
- `minimize`: Nelder-Mead, Powell, CG, BFGS, Newton-CG, L-BFGS-B, TNC, COBYLA, COBYQA, SLSQP, trust-constr, dogleg, trust-ncg, trust-krylov and trust-exact, with bounds and constraints where SciPy has them.
- Equations: `root` with all ten methods, `fsolve`, `df_sane`.
- Squares: `least_squares`, `leastsq`, `curve_fit`, `lsq_linear`, `nnls`, `isotonic_regression`.
- Pieces: `approx_derivative`, `approx_fprime`, `check_grad`, `line_search`, `hessian_update`, `lbfgs_inv_hess`, `rosen`.

The method is a value with its own options, `method: .Some(.LbfgsB(optimize.LbfgsB { maxcor: 20 }))`. What a call is given beside the function decides its name: `minimize_jac`, `minimize_hess`, `minimize_hessp`, `minimize_joint`, `minimize_constrained`. `minimize_ask` has one closure that answers for all: the value, the derivatives and those of each constraint, by its place in the list.

## What differs from scipy

- `fsolve` and `root` with `Hybr` or `Lm` call the function twice less, `trust-*` count one product less with `hessp`, and TNC does not ask at a start outside the bounds.
- `root` is the only way to Broyden's and the other methods for large systems; they have no classes. A preconditioner of `Krylov` is a matrix. `root_sized` takes a norm of your own.
- SLSQP takes the derivatives of constraints with the differences it takes for the function.
- Fixed variables work together with constraints in COBYLA and COBYQA, and COBYQA takes the violation from the values it was given. SciPy fails or is wrong there.
- trust-constr works with dense matrices. With more equalities than variables it goes on by singular values where SciPy stops with an error. `keep_feasible` of the bounds is one of its options.
- trust-krylov goes to the edge where the Hessian is 0, and takes the last step where SciPy gives up one step early.
- `return_all` of Newton-CG keeps all places, not the last one many times.
- `lsq_linear` leaves out a column of rounding noise in `unbounded_sol`, and keeps the place where a step of `trf` was cut back.
- The messages of `leastsq` carry no numbers.

## How it was checked

SciPy 1.18.1's own tests ran with a recorder, and 29,125 cases of our own were given to SciPy: the problems of Moré, Garbow and Hillstrom, of Hock and Schittkowski, fits of NIST's set, and random ones. The functions are written down as lists of steps, so both sides work with the same numbers. Compared are the point, the value, the derivatives, the numbers of rounds and calls, the status and the message.

| | Calls | Same | SciPy is wrong or leaves it open | Different |
| --- | --- | --- | --- | --- |
| SciPy's tests | 3,370 | 3,360 | 8 | 2 |
| `minimize` | 15,488 | 15,205 | 259 | 24 |
| Other cases | 13,637 | 13,630 | 0 | 7 |

A search repeats every rounding error, so the tolerance comes from SciPy itself: each case ran there 3 to 40 more times with functions that differ in their last digits, and an answer may be as far off as 100 times what those runs moved. A count that they change is not compared. 102 calls needed more room, and count as the same:

That room was needed often. Of the 32,495 recorded calls 24,402 agree without it and 7,793 with it: 4,666 of these with room below 10⁻⁶, 1,239 below 10⁻³ and 1,888 above. So the end values were compared on their own, for all 11,651 accepted calls with any difference at all, step counts included: 10,601 end at the same value to 10⁻⁶, 554 end lower than SciPy and 496 higher. Where the room of the value is known, 407 of 426 that end higher do so by no more than 3 times what SciPy itself moves.

- TNC, COBYLA, COBYQA, SLSQP and trust-constr (75). They end at the same value and are as far from the limits, to 10⁻⁶, and at the same point to 10⁻³, after another number of steps.
- `least_squares` and `leastsq` where columns of the Jacobian say the same (24). Many points are equally good and rounding picks one; the residuals agree to 10⁻⁶.
- `root` with Krylov and one fit (3) fail here, and in SciPy for some of the changed functions.

The 267 calls where SciPy is wrong or leaves it open: `return_all` of Newton-CG, the value after `ABNORMAL` in L-BFGS-B, two faults of trust-krylov, a violation that COBYQA takes at another point, and counts that the bracketing methods never write.

The 31 different ones of our own cases are 17 of BFGS and L-BFGS-B, 3 of SLSQP, 2 of TNC, 2 of the trust regions, 4 of `least_squares`, and one each of `lsq_linear`, `fsolve` and `curve_fit`. Most stop a few steps earlier or later. In one a fit from a start with two equal parts stays in the saddle between two solutions, which SciPy leaves by rounding. The two of SciPy's tests are fits with another `ier`, 3 for 1.

1,025 of the calls are kept as tests in [`optimize_check`](../optimize_check).

## Speed

Milliseconds, the best of several runs, one core, Apple Silicon, both taking turns on a busy machine.

| | Blood | SciPy |
| --- | --- | --- |
| `brentq` | 0.0004 | 0.0038 |
| Nelder-Mead, 10 variables | 0.29 | 24 |
| BFGS, 20 | 0.083 | 7.6 |
| BFGS, 200 | 23 | 551 |
| L-BFGS-B, 200 | 9.2 | 34 |
| L-BFGS-B, 10,000 | 5,294 | 7,354 |
| trust-exact, 200 | 225 | 264 |
| COBYLA, 12 | 5.5 | 512 |
| COBYQA, 12 | 197 | 915 |
| SLSQP, 100 with bounds | 156 | 156 |
| trust-constr, 100 with bounds | 227 | 90 |
| `root`, `Hybr`, 300 equations | 15 | 39 |
| `least_squares`, `Trf`, 300 | 20 | 29 |
| `curve_fit`, 1,000 points | 0.21 | 0.21 |
| `nnls`, 300 | 29 | 27 |
| `lsq_linear`, `Trf`, 300 | 60 | 37 |
| `lsq_linear`, `Bvls`, 300 | 80 | 46 |
| `isotonic_regression`, 10,000 | 0.055 | 0.033 |

In small problems SciPy's time is mostly that of calling Python. Nothing measured took three times as long as in SciPy.

## What is not here

- The older names `fmin`, `fmin_bfgs`, `fmin_l_bfgs_b` and so on: each is a method of `minimize`. `broyden1`, `newton_krylov` and so on are methods of `root`.
- Classes of your own for updates of the Hessian or the Jacobian.
- Sparse Jacobians and the factorizations `NormalEquation` and `AugmentedSystem` in trust-constr. `least_squares` and `lsq_linear` do take sparse ones.
- Complex steps for derivatives in `minimize` and `least_squares`; `approx_derivative_cs` has them.
- Complex numbers in `root`; `newton` takes them.
- `workers`, callbacks and printing, `float32`, `longdouble`, object and masked arrays, array API backends.
