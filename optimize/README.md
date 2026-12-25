# optimize

Minima, roots, fits, linear programs, assignment and global searches, as `scipy.optimize` has them.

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

## Linear programs, assignment and global searches

```blood
let plan = optimize.linprog([20.0, 15.0], optimize.Linprog {
    a_ub: .Some(optimize.LpMatrix.dense(nd.array([2, 2], [-0.3f64, -0.4, -0.4, -0.2]))), b_ub: [-2.0, -1.5], bounds: [(0.0, 9.0), (0.0, 6.0)],
})
let pack = optimize.milp([-10.0, -13.0, -7.0], optimize.Milp {
    integrality: [.Integer], bounds: [(0.0, 1.0)],
    constraints: [optimize.LpConstraint { a: optimize.LpMatrix.dense(nd.array([1, 3], [3.0f64, 4.0, 2.0])), lb: [0.0], ub: [6.0] }],
})
let (worker, job) = optimize.linear_sum_assignment(costs)?
let g = nprand.default_rng(1)
let low = optimize.differential_evolution({ x => valley(x) }, [(0.0, 5.0), (0.0, 5.0)], mut g)
```

`plan.x` is (2, 3.5), `plan.fun` 92.5, and `plan.ineqlin.marginals` says what one unit more of each limit would change. `LpMatrix.triplets` makes a sparse matrix from rows, columns and values.

`linprog` is a dual simplex method with a sparse LU factorization, steepest edge prices and presolve; a primal simplex method finishes what is left. `milp` adds branch and bound with cuts, strong branching and searches near the best point. The searches are `differential_evolution`, `dual_annealing`, `basinhopping`, `shgo`, `direct` and `brute`. A name with `_ask` takes a function that also answers for derivatives and constraints; `_constrained` takes the constraints as a second function.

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

Linear programs:

- `method` has three names and one meaning: `HighsIpm` runs the simplex method too. Where several points are best, another one than SciPy's may come out.
- Without a solution the arrays are empty and `fun` is `nan`, where SciPy has `None`. The messages are shorter.
- Entries of at most 10⁻⁹ count. HiGHS drops them.
- Costs and limits are not judged by their size: where the numbers of one row or of the costs are ten powers of ten apart, a point that is within the tolerances may be far from the best one, with status 0.
- Semi-continuous variables need finite bounds.

Assignment:

- `linear_sum_assignment` fails with `.Infeasible` or `.Invalid`. The `partial_guess` of `TwoOpt` may be in any order.

Global searches:

- The random ones take a `nprand.Generator` and follow the path of SciPy with `rng=np.random.default_rng(seed)`. The older stream of `seed=` with `RandomState` is not there.
- `differential_evolution` takes its constraints as one function with `con_lb` and `con_ub`, and `jac` is always the gradient. The starts `Sobol` and `Halton` take a `SeedSequence`, for SciPy's points the first child of the seed.
- `shgo` visits neighbours in the order in which they were joined. SciPy takes the order of a Python set, on which its answer can depend. With `local_iter` the search begins at the lowest start. A `tol` or a limit of the local method is heeded, not dropped.
- `direct` has no fixed room for boxes, and its closure is told the best point so far, not the last.
- A closure that returns true ends a search. `dual_annealing` with a `maxiter` of 0 ends at once; SciPy's never does.

## How it was checked

### Local methods, roots and fits

SciPy 1.18.1's own tests ran with a recorder, and 29,125 cases of our own were given to SciPy: the problems of Moré, Garbow and Hillstrom, of Hock and Schittkowski, fits of NIST's set, and random ones. The functions are written down as lists of steps, so both sides work with the same numbers. Compared are the point, the value, the derivatives, the numbers of rounds and calls, the status and the message.

| | Calls | Same | Differs, judged for this package or left open | Different |
| --- | --- | --- | --- | --- |
| SciPy's tests | 3,370 | 3,360 | 8 | 2 |
| `minimize` | 15,488 | 15,205 | 259 | 24 |
| Other cases | 13,637 | 13,630 | 0 | 7 |

A search repeats every rounding error, so the tolerance comes from SciPy itself: each case ran there 3 to 40 more times with functions that differ in their last digits, and an answer may be as far off as 100 times what those runs moved. A count that they change is not compared. 102 calls needed more room, and count as the same:

- TNC, COBYLA, COBYQA, SLSQP and trust-constr (75). They end at the same value and are as far from the limits, to 10⁻⁶, and at the same point to 10⁻³, after another number of steps.
- `least_squares` and `leastsq` where columns of the Jacobian say the same (24). Many points are equally good and rounding picks one; the residuals agree to 10⁻⁶.
- `root` with Krylov and one fit (3) fail here, and in SciPy for some of the changed functions.

That room was needed often. Of the 32,495 recorded calls 24,402 agree without it and 7,793 with it: 4,666 of these with room below 10⁻⁶, 1,239 below 10⁻³ and 1,888 above. So the end values were compared on their own, for all 11,651 accepted calls with any difference at all, step counts included: 10,601 end at the same value to 10⁻⁶, 554 end lower than SciPy and 496 higher. Where the room of the value is known, 407 of 426 that end higher do so by no more than 3 times what SciPy itself moves.

The 267 calls judged for this package or left open: `return_all` of Newton-CG, the value after `ABNORMAL` in L-BFGS-B, two faults of trust-krylov, a violation that COBYQA takes at another point, and counts that the bracketing methods never write.

The 31 different ones of our own cases are 17 of BFGS and L-BFGS-B, 3 of SLSQP, 2 of TNC, 2 of the trust regions, 4 of `least_squares`, and one each of `lsq_linear`, `fsolve` and `curve_fit`. Most stop a few steps earlier or later. In one a fit from a start with two equal parts stays in the saddle between two solutions, which SciPy leaves by rounding. The two of SciPy's tests are fits with another `ier`, 3 for 1.

1,025 of the calls are kept as tests in [`optimize_check`](../optimize_check).

### Linear programs, assignment and global searches

SciPy 1.18.1's own tests ran with a recorder around the functions, and more cases were made: every option, empty and fixed variables, `nan` and `inf`, and random programs that are degenerate, infeasible, unbounded or badly scaled.

| | Calls | Same | Differs, judged for this package | Not offered | Different |
| --- | --- | --- | --- | --- | --- |
| SciPy's tests | 1,032 | 1,024 | 2 | 5 | 1 |
| Random linear programs | 20,000 | 19,984 | 16 | 0 | 0 |
| Random programs with whole numbers | 9,000 | 8,773 | 227 | 0 | 0 |
| Other cases | 2,034 | 2,023 | 10 | 0 | 1 |
| NETLIB | 117 | 116 | 1 | 0 | 0 |

A linear program can have many best points. So the value and the status are compared with SciPy's, and the point and the multipliers are checked by themselves: limits hold, signs are right, and both sides give the same value. The global searches are compared step for step: the point, the value and the number of rounds and calls, with a tolerance that comes from how far SciPy's own answer moves when the last digit of the function does.

In the calls judged for this package SciPy calls a program infeasible that has a point, leaves a program open that is settled here, drops small entries, or runs out of room in `direct`. The check asks for a proof: a point that satisfies everything, or the bound. Three of the linear programs that SciPy leaves open were looked at again: they are infeasible here, and SciPy's `highs-ipm` says the same.

The two different ones, one through `dual_annealing` and one through `shgo`, use COBYQA as the local method and need a few calls more or less than SciPy. The points agree to 10⁻⁶.

39 programs of MIPLIB and of HiGHS's tests were solved with a limit of 10 seconds. 35 reach the proven value. `stein45` takes 47 seconds, `misc07` more than 50, and `mas76` and `pk1` are not proven, by SciPy in 20 seconds neither. SciPy's benchmark `piperout-27` finds no point in a minute, here and in SciPy.

667 of the calls are kept as tests in [`optimize_lp_check`](../optimize_lp_check).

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

In small problems SciPy's time is mostly that of calling Python. Nothing of these took three times as long as in SciPy.

| | Blood | SciPy |
| --- | --- | --- |
| `linprog`, 25FV47 of NETLIB, 1,571 variables | 112 | 108 |
| `linprog`, WOODW, 8,405 variables | 48 | 55 |
| `linprog`, D2Q06C, 5,167 variables | 514 | 489 |
| `linprog`, TRUSS, 8,806 variables | 2,683 | 2,487 |
| `linprog`, DFL001, 12,230 variables | 6,945 | 4,104 |
| `linprog`, PILOT87, 4,883 variables | 8,258 | 3,176 |
| `milp`, l152lav, 1,989 variables | 534 | 2,341 |
| `milp`, gesa3, 1,152 variables | 329 | 963 |
| `milp`, a magic square of 5 × 5 | 953 | 37,828 |
| `milp`, modglob, 422 variables | 1,982 | 400 |
| `linear_sum_assignment`, 500 × 500 | 8.1 | 10 |
| `linear_sum_assignment`, 2,000 × 2,000 | 281 | 278 |
| `quadratic_assignment`, 200 nodes | 324 | 185 |
| `quadratic_assignment`, `TwoOpt`, 60 nodes | 8.1 | 1,139 |
| `differential_evolution`, 10 variables | 35 | 531 |
| `dual_annealing`, 10 variables | 7.5 | 168 |
| `shgo`, 4 variables, 512 Sobol points | 71 | 230 |
| `direct`, 10 variables | 0.24 | 3.4 |

Of 33 programs of NETLIB that take longer than 20 ms or so the typical one takes 1.17 times SciPy's time, and of 33 programs with whole numbers 0.79. In the searches SciPy's time is mostly that of calling Python.

More than three times slower are: `gosh` of NETLIB (266 ms, SciPy 17), which HiGHS finds infeasible before the first step; with whole numbers `p0548` (251 and 44), `modglob` (1,982 and 400), `misc03` (1,280 and 345), `misc07` and `stein45`. QAP12 of NETLIB takes SciPy 72 seconds and more than 100 here; QAP15 was not run.

## What is not here

- The older names `fmin`, `fmin_bfgs`, `fmin_l_bfgs_b` and so on: each is a method of `minimize`. `broyden1`, `newton_krylov` and so on are methods of `root`.
- Classes of your own for updates of the Hessian or the Jacobian.
- Sparse Jacobians and the factorizations `NormalEquation` and `AugmentedSystem` in trust-constr. `least_squares` and `lsq_linear` do take sparse ones.
- Complex steps for derivatives in `minimize` and `least_squares`; `approx_derivative_cs` has them.
- Complex numbers in `root`; `newton` takes them.
- An interior point method, and the options of HiGHS that choose one or print.
- The deprecated methods `simplex`, `revised simplex` and `interior-point` of `linprog`, with their callback.
- A polishing function of one's own for `differential_evolution`, `workers`, a sampling function for `shgo`, and its option `symmetry`, which does nothing in SciPy.
- Sobol points in more than 256 variables.
- `workers`, callbacks and printing, `float32`, `longdouble`, object and masked arrays, array API backends.
