# sparselinalg

Equations, eigenvalues, singular values and functions of large sparse matrices, real and complex, as `scipy.sparse.linalg` has them. Works on the `Csr` matrices of [`sparse`](../sparse), or on nothing but a function that gives A x.

```blood
let grid = sparselinalg.LaplacianNd { grid_shape: [30, 20], boundary_conditions: .Dirichlet }
let a = sparselinalg.scaled(grid.tosparse(), -1.0)
let b = std.Vec.filled(600, 1.0f64)
let x = sparselinalg.spsolve(a, b)?
let lu = sparselinalg.splu(a)?                                          // lu.solve(b), as often as you like
let y = sparselinalg.cg(a, b, sparselinalg.Iter { rtol: 1e-10 })        // y.x and y.info
let ilu = sparselinalg.spilu(a)?
let z = sparselinalg.gmres_with({ v => sparselinalg.times(a, v) }, { r => ilu.solve(r) }, b, sparselinalg.Gmres { rtol: 1e-10 })
let e = sparselinalg.eigsh(a, sparselinalg.Eigsh { k: 4, sigma: .Some(0.0) })?   // e.w and e.v, next to 0
let s = sparselinalg.svds(a, sparselinalg.Svds { k: 3 })?               // s.u, s.s and s.vh
let h = sparselinalg.expm_multiply(sparselinalg.scaled(a, -0.1), b)?    // exp(-0.1 a) b
```

What is here:

- Direct: `spsolve`, `splu`, `spilu`, `factorized`, `inv`, `spsolve_triangular`, `is_sptriangular`, `spbandwidth`.
- Step by step: `cg`, `bicg`, `bicgstab`, `cgs`, `tfqmr`, `qmr`, `minres`, `gmres`, `lgmres`, `gcrotmk`, `lsqr`, `lsmr`.
- Eigenvalues and singular values: `eigs`, `eigsh`, `lobpcg`, `svds` in three ways.
- Functions and sizes: `expm`, `expm_multiply`, `matrix_power`, `funm_multiply_krylov`, `norm`, `onenormest`, `LaplacianNd`.

## What differs from scipy

- There is no `LinearOperator`. A call that ends in `_with` takes functions in place of matrices: `cg_with`, `eigsh_with`, `svds_with`. A preconditioner is a matrix in the options or a function in `_with`.
- Right sides are lists. A call that ends in `_all` takes an array with a right side in each column, and `spsolve_sparse` a sparse one.
- Options are fields of a struct, and words are enums: `Eigs { which: .LR }`, `Ilu { milu: .Smilu1 }`. `drop_rule` is the four fields `basic`, `quota`, `dynamic` and `interpolate`.
- A singular matrix fails with `linalg.Error`; `spsolve` of scipy warns and gives nan. `splu` and `spsolve` call a matrix singular when a pivot is exactly 0, `inv` also when rounding leaves no digit of the answer. When `eigs`, `eigsh` or `svds` run out of rounds, they fail with `ArpackError.NoConvergence`, which holds what was found.
- The solvers never fail: `info` or `istop` tells how they ended. `lobpcg` has the field `converged`.
- `info` 0 is true: when a solver believes that it is done, b - A x is measured, and it goes on or ends with another `info` where that is too large. scipy's can say 0 for an x that is far off, above all when A is singular. For `maxiter` 0, `info` is 0 only if the start is good enough. `minres` measures against |A| |x| and not against |b|, as in scipy, and for a singular A it gives the x of least squares with `info` 0.
- With nan in b, x is nan and `info` is not 0.
- `minres` ends with `info` -1 for a preconditioner with eigenvalues below 0, and with `check` -2 or -3 for a matrix that is not its own transposed conjugate, where scipy raises an error.
- `tfqmr` puts the preconditioner to the right of A. scipy's order of the two solves another equation unless they commute.
- `svds` with `.Lobpcg` goes on until the values are there, where scipy stops after 20 rounds with what it has. That takes longer. With a `maxiter` that is not enough it fails.
- `expm` and `expm_multiply` fail with `linalg.Error.NotConverged` where scipy raises an error or never comes back: for numbers that are not finite, and for a matrix so large that no digit is left or that it takes more than ten million products.
- `norm(a, .One)` is of the whole matrix, `norm_axis` of each row or column, and `norm_two` is the largest singular value.
- `expm_multiply_times` gives the answer for several times. It is right for a `start` far from 0 too, where scipy's loses digits. `gcrotmk` and `lgmres` give the directions to keep for the next call as `kept`.
- Random starts come from `seed`, so an answer is the same each time, but the numbers are not those of scipy.
- `svds` with `.Propack` runs from the shorter side of the matrix.

## The range of numbers

`eigs`, `eigsh`, `svds`, `lsqr`, `lsmr`, `minres`, `qmr`, `gmres`, `gcrotmk`, `lgmres` and the norms hold from 1e-300 to 1e300. `cg`, `bicg`, `bicgstab`, `cgs` and `tfqmr` multiply numbers of the size of A and b with each other: far from 1 they can end without an answer, and then `info` is not 0.

What is not right:

- `expm` of a matrix that is no triangle loses about as many digits as its norm has.
- `svds` with `.Arpack` and `.Lobpcg` works with squares, so singular values below 1e-8 of the largest have few digits or are not found.
- `istop` 1 or 2 of `lsqr` and `lsmr` rests on numbers that are carried along, not on a last look at b - A x. With tolerances near 1e-13 what is left is rounding, and that can be hundreds of times what was asked for.

## How it was checked

scipy 1.18.1's own tests ran with a recorder around the functions, and all functions but three, which those tests call often enough, got cases of their own: real and complex, one row, no numbers, zeros on the diagonal, equal eigenvalues, missing rank, bad scales, and the options. All the calls were made again here:

| | Calls | Same answer | Differs, judged for this package | Rounding decides | Not offered here |
| --- | --- | --- | --- | --- | --- |
| From scipy's tests | 4,829 | 4,619 | 19 | 4 | 187 |
| Cases of their own | 13,024 | 12,240 | 597 | 187 | 0 |

- "Same" means to 9 digits of each number, or to 1e-12 of the largest, but for the following. Eigenvalues and singular values may be off by ten times the `tol` that was asked for, and by 1e-11 of the size of A. Their vectors count by how well they fit, not by their numbers. `expm` may be off by more than 9 digits when the 1-norm of A is above 1e11, and `expm_multiply` with a given trace by 1e-7. `onenormest` starts at random, so it has to give what scipy gives for one of 200 starts. The history of `lobpcg` counts to 6 digits. For `lsqr` and `lsmr`, residuals that are nothing but rounding count as equal.
- Some answers of iterative methods move when the last digits of the input change. Such a call was made 40 times with other last digits, and the answers have to meet within ten times the widest move. "Rounding decides" are the calls where that move is a thousandth or more, so that scipy's answer says little: the solvers 123, `eigs` and `eigsh` 56, `svds` 3, `lobpcg` 2 and the exponential 2. Three calls of `spilu` have a limit between equal numbers, so that rounding decides which one is dropped. Two calls of scipy's tests have an A that is not linear.
- scipy's own: `svds` with PROPACK gives singular values that A does not have, mostly 0 (360). In 73 of these calls this package finds no answer either and says so. In 152 calls `svds` stops before the values are there, in 22 it or `eigs` gives up where the answer is found here, and 5 more of `svds` and `lobpcg` are not finished on either side, which only this package says. `lsqr` (19) and `tfqmr` (4) say that they are done when they are not, `minres` throws x far away on a singular matrix (8), and `lsqr` gives another reason to end (1). `norm` overflows or gives 0 for small numbers (25). `LaplacianNd` is wrong on a grid with a side of one point, and for `m` beyond a side (14). `gcrotmk` divides by 0 (4). `expm_multiply` loses digits with a `start` other than 0 (2).
- `spilu` repeats two faults of SuperLU, so that the factors are the same: for real matrices the limit of U ignores columns of negative numbers, and after a row is dropped the next is judged by the size of another.
- Not offered: `aslinearoperator` (175), `eigs` and `eigsh` of a dense matrix with nearly all its eigenvalues (7), a callback of `gmres` that scipy has given up (4), `use_solver` (1).

320 of the calls are kept as tests in [`sparselinalg_check`](../sparselinalg_check).

## Speed

Milliseconds, the best of many calls, one core, Apple Silicon, while the machine had other work. The matrix is that of a square grid with five numbers in a row.

| | Blood, 400 rows | scipy | Blood, 3,600 | scipy | Blood, 22,500 | scipy |
| --- | --- | --- | --- | --- | --- | --- |
| `splu` | 0.3 | 0.23 | 5.2 | 4.1 | 58 | 37 |
| `spsolve` | 0.23 | 0.19 | 4.3 | 3.7 | 44 | 35 |
| `spilu` and a `solve` | 0.26 | 0.24 | 5.4 | 3.9 | 44 | 32 |
| `solve` of a `splu` | 0.008 | 0.01 | 0.1 | 0.11 | 0.85 | 0.85 |
| `cg`, 50 steps | 0.056 | 0.42 | 0.84 | 1.4 | 5 | 5.6 |
| `bicgstab`, 50 | 0.1 | 0.88 | 1.6 | 3 | 9.9 | 12 |
| `minres`, 50 | 0.065 | 0.78 | 1.1 | 3.2 | 6.7 | 13 |
| `gmres`, 5 rounds of 20 | 0.22 | 4.5 | 2.5 | 11 | 18 | 31 |
| `lgmres`, 3 rounds | 0.33 | 2.6 | 3.2 | 3.7 | 24 | 12 |
| `lsqr`, 50 | 0.11 | 0.89 | 1.3 | 3.6 | 8.7 | 15 |
| `lsmr`, 50 | 0.12 | 0.89 | 1.5 | 2.7 | 8.8 | 11 |
| `eigsh`, 6 largest | 0.83 | 1.8 | 27 | 13 | 260 | 119 |
| `eigsh`, 6 next to 0 | 1.1 | 1.6 | 25 | 22 | 365 | 338 |
| `eigs`, 6 largest | 0.87 | 2.5 | 22 | 14 | 145 | 73 |
| `lobpcg`, 4 columns, 20 rounds | 3.3 | 3.4 | 29 | 14 | 143 | 70 |
| `svds`, 6 largest | 0.84 | 2.2 | 19 | 14 | 352 | 222 |
| the same with `.Propack` | 5 | 2.7 | 64 | 21 | 107 | 76 |
| `expm_multiply` | 0.06 | 0.32 | 0.7 | 1.1 | 3.8 | 5 |
| `onenormest` | 0.017 | 0.14 | 0.23 | 0.58 | 1.5 | 3.1 |
| `norm` | 0.0002 | 0.002 | 0.003 | 0.002 | 0.016 | 0.004 |
| `expm` | 17 | 38 |  |  |  |  |

- The solvers gain most on small matrices, where scipy spends its time between the steps. The factorizations take 1.1 to 1.6 times as long as SuperLU.
- Eigenvalues and singular values of the larger matrices take up to 2.2 times as long, `svds` with `.Propack` at 3,600 rows three times. That time goes into products with dense columns, for which scipy calls Apple's library.
- `norm` of 112,000 numbers takes four times as long, 0.016 ms.
- With `.Propack`, 300 directions are not enough at 22,500 rows, for either side: the times there are those until it gives up.

[`sparselinalg_bench`](../sparselinalg_bench) makes these calls.

## Not here

`use_solver` and UMFPACK, single precision, long doubles, arrays of objects, callbacks, printing on the way, and names that scipy has given up. `eigs` and `eigsh` find fewer values than the matrix has rows: for all of them use [`scilinalg`](../scilinalg).
