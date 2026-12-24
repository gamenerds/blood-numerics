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

@CHECK@

@SPEED@

## What is not here

- The older names `fmin`, `fmin_bfgs`, `fmin_l_bfgs_b` and so on: each is a method of `minimize`. `broyden1`, `newton_krylov` and so on are methods of `root`.
- Classes of your own for updates of the Hessian or the Jacobian.
- Sparse Jacobians and the factorizations `NormalEquation` and `AugmentedSystem` in trust-constr. `least_squares` and `lsq_linear` do take sparse ones.
- Complex steps for derivatives in `minimize` and `least_squares`; `approx_derivative_cs` has them.
- Complex numbers in `root`; `newton` takes them.
- `workers`, callbacks and printing, `float32`, `longdouble`, object and masked arrays, array API backends.
