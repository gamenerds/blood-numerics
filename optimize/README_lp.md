# Linear programs, assignment and global searches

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

Linear programs:

- `method` has three names and one meaning: `HighsIpm` runs the simplex method too. Where several points are best, another one than SciPy's may come out.
- Without a solution the arrays are empty and `fun` is `nan`, where SciPy has `None`. The messages are shorter.
- Entries of at most 10⁻⁹ count. HiGHS drops them.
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

SciPy 1.18.1's own tests ran with a recorder around the functions, and more cases were made: every option, empty and fixed variables, `nan` and `inf`, and random programs that are degenerate, infeasible, unbounded or badly scaled.

| | Calls | Same | scipy is wrong | Not offered | Different |
| --- | --- | --- | --- | --- | --- |
| SciPy's tests | 1,032 | 1,024 | 2 | 5 | 1 |
| Random linear programs | 20,000 | 19,984 | 16 | 0 | 0 |
| Random programs with whole numbers | 9,000 | 8,773 | 227 | 0 | 0 |
| Other cases | 2,034 | 2,023 | 10 | 0 | 1 |
| NETLIB | 117 | 116 | 1 | 0 | 0 |

A linear program can have many best points. So the value and the status are compared with SciPy's, and the point and the multipliers are checked by themselves: limits hold, signs are right, and both sides give the same value. The global searches are compared step for step: the point, the value and the number of rounds and calls, with a tolerance that comes from how far SciPy's own answer moves when the last digit of the function does.

Where scipy is wrong it calls a program infeasible that has a point, leaves a program open that is settled here, drops small entries, or runs out of room in `direct`. The check asks for a proof: a point that satisfies everything, or the bound. Three of the linear programs that scipy leaves open were looked at again: they are infeasible here, and scipy's `highs-ipm` says the same.

The two different ones, one through `dual_annealing` and one through `shgo`, use COBYQA as the local method and need a few calls more or less than SciPy. The points agree to 10⁻⁶.

39 programs of MIPLIB and of HiGHS's tests were solved with a limit of 10 seconds. 35 reach the proven value. `stein45` takes 47 seconds, `misc07` more than 50, and `mas76` and `pk1` are not proven, by SciPy in 20 seconds neither. SciPy's benchmark `piperout-27` finds no point in a minute, here and in SciPy.

667 of the calls are kept as tests in [`optimize_lp_check`](../optimize_lp_check).

## Speed

Milliseconds, the best of several runs, one core, Apple Silicon, both taking turns on a busy machine.

| | Blood | scipy |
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

- An interior point method, and the options of HiGHS that choose one or print.
- The deprecated methods `simplex`, `revised simplex` and `interior-point` of `linprog`, with their callback.
- A polishing function of one's own for `differential_evolution`, `workers`, a sampling function for `shgo`, and its option `symmetry`, which does nothing in SciPy.
- Sobol points in more than 256 variables.
- `float32`, `longdouble`, object and masked arrays, array API backends and printing.
