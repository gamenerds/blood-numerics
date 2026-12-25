# scilinalg

Factors, equations and functions of matrices, real and complex, as `scipy.linalg` has them. Works on [`nd`](../nd) arrays, and on stacks of matrices where scipy does.

```blood
let a: nd.Array<f64> = nd.of([2, 2], [4.0, 1.0, 1.0, 3.0])
let x = scilinalg.solve(a, nd.of([2], [1.0, 2.0]), scilinalg.Solve { assume: .Positive })?
let e = scilinalg.eigh(a)?                      // e.w and e.v
let f = scilinalg.qr(a, scilinalg.QrOptions { mode: .Economic, pivoting: true })?
let r = scilinalg.sqrtm(a)?                     // always complex
let k = scilinalg.solve_continuous_are(a, a, a, a)?
```

What is here: every function of `scipy.linalg` and of `scipy.linalg.interpolative`, but for the raw calls of BLAS and LAPACK. That is equations (`solve`, banded, Toeplitz, circulant, Sylvester, Lyapunov, Riccati, least squares), factors (LU, Cholesky, LDL, QR with updates, RQ, SVD, polar, cosine-sine, Schur, QZ, Hessenberg), eigenvalues, functions of matrices, and the matrices with a name.

## What differs from scipy

- Options are fields of a struct and enums: `qr(a, QrOptions { mode: .R })`. Answers of several parts are structs with scipy's names.
- A function whose answer may turn complex always gives complex numbers: `eig`, `sqrtm`, `logm`, `funm`, `fractional_matrix_power`. For `output="complex"` of a real matrix, give `a.to_complex()`.
- There is no warning about a badly conditioned matrix. `rcond(a)` tells how bad it is.
- `solve_toeplitz(c, r, b)` and `matmul_toeplitz(c, r, x)` take both borders. For `r = None`, give the conjugate of `c`.
- A Schur form in an order of your own is `schur_sorted(a, keep)`, and `qz_sorted(a, b, keep)` for a pair.
- `eig` of a pair gives the eigenvalues as `alpha` and `beta` too, and `cossin` takes the whole matrix with the sizes `p` and `q`.
- `interpolative.svd` is `interp_svd`. The functions that end in `_by` take the products with a matrix instead of the matrix. `pascal_exact` and `invpascal_exact` give whole numbers.
- `overwrite_a`, `check_finite`, `lwork`, the choice of a LAPACK driver, and arguments that only leave out part of an answer do not exist. Matrices with nan or infinity fail where scipy checks for them.

## The range of numbers

Eigenvalues, Schur forms, singular values, `eigh`, roots, logarithms, powers, signs, `lstsq`, Sylvester and Lyapunov equations bring a matrix near 1 by a power of 2 first, so they hold from 1e-300 to 1e300. Every function ends for every finite matrix.

What is not right:

- `expm` loses about as many digits as the norm of the matrix has, unless it is a triangle or the answer is 0: `expm(-1e15 * ones(3, 3))` is off by 5 %, as scipy's is by more. Where no digit is left, beyond a norm of about 4e15, the answer is nan, and `sinhm`, `coshm`, `tanhm`, `cosm`, `sinm` and `expm_frechet` fail. scipy raises an error or never comes back.
- `solve_sylvester` and the Lyapunov equations do not notice when there is no answer, as when A and -B share an eigenvalue: they give large numbers, as scipy does.

## How it was checked

scipy 1.18.1's own tests ran with a recorder around the functions, and every function got cases of its own: one element, no elements, zeros, equal eigenvalues, missing rank, scales of 1e120 and 1e-120, and sizes on both sides of the borders where the algorithms change.

| | Calls | Same answer | Differs, judged for this package | Not offered here |
| --- | --- | --- | --- | --- |
| From scipy's tests | 12,946 | 12,835 | 94 | 17 |
| Cases of their own | 10,379 | 10,320 | 59 | 0 |

- "Same" means to 9 digits of each number, or to 1e-12 of the largest. A badly conditioned answer may be off by ten times what it moves by when the last bits of the input change.
- Vectors and factors may differ in sign, phase or order. For these the product and the form count.
- Not offered: `ordqz` with a function (5 calls, see `qz_sorted`), and `solve_banded` with other widths for each matrix of a stack (12).
- scipy's own: `solve_sylvester` and `solve_continuous_lyapunov` are wrong for real matrices with a complex right side (84). An `interpolative` decomposition of a complex operator to a precision stands for the conjugate matrix (36). `qr_multiply` with a matrix without numbers gives the wrong shape (17). `subspace_angles` loses small angles beside large ones (6). There are 10 more in `lu`, `bandwidth`, `cholesky` and `expm`.

827 of the calls are kept as tests in [`scilinalg_check`](../scilinalg_check).

## Speed

Milliseconds, the best of many, one core, Apple Silicon. scipy works with Apple's matrix library.

| | Blood, 10 × 10 | scipy | Blood, 100 | scipy | Blood, 500 | scipy |
| --- | --- | --- | --- | --- | --- | --- |
| `solve` | 0.0013 | 0.0097 | 0.27 | 0.11 | 13 | 3.6 |
| `solve_banded`, 5 diagonals | 0.0005 | 0.0098 | 0.0055 | 0.015 | 0.031 | 0.047 |
| `solve_toeplitz` | 0.0007 | 0.0082 | 0.018 | 0.020 | 0.36 | 0.34 |
| `cholesky` | 0.0005 | 0.0020 | 0.091 | 0.019 | 4.1 | 0.38 |
| `qr` | 0.0025 | 0.0035 | 0.44 | 0.18 | 20 | 4.6 |
| `hessenberg` | 0.0036 | 0.013 | 0.62 | 0.28 | 37 | 6.9 |
| `schur` | 0.013 | 0.017 | 5.2 | 2.4 | 180 | 48 |
| `qz` | 0.021 | 0.025 | 5.9 | 5.6 | 542 | 539 |
| `eig` | 0.018 | 0.021 | 5.7 | 3.0 | 164 | 82 |
| `eig` of a pair | 0.026 | 0.042 | 6.3 | 5.0 | 441 | 582 |
| `eigh` | 0.0061 | 0.014 | 0.83 | 0.59 | 31 | 22 |
| `eigh`, complex | 0.0079 | 0.017 | 2.0 | 1.3 | 98 | 32 |
| `eigh_tridiagonal` | 0.0036 | 0.0081 | 0.28 | 0.19 | 2.6 | 1.6 |
| `svd` | 0.014 | 0.012 | 1.7 | 0.75 | 56 | 21 |
| `lstsq` | 0.015 | 0.018 | 1.9 | 1.0 | 69 | 33 |
| `cossin` | 0.011 | 0.058 | 1.2 | 1.3 | 35 | 62 |
| `solve_sylvester` | 0.033 | 0.053 | 12 | 5.6 | 413 | 156 |
| `solve_continuous_are` | 0.21 | 0.33 | 49 | 63 |  |  |
| `expm` | 0.0046 | 0.0026 | 1.00 | 0.21 | 71 | 7.0 |
| `sqrtm` | 0.011 | 0.010 | 3.6 | 1.5 | 112 | 126 |
| `logm` | 0.045 | 0.46 | 14 | 3.9 | 383 | 120 |
| `cosm` | 0.0072 | 0.0072 | 4.2 | 0.58 | 246 | 29 |
| `interp_decomp`, rank 5 | 0.0042 | 0.11 | 0.14 | 0.50 | 2.0 | 4.3 |

Small matrices are mostly faster here. Large ones are slower: most algorithms for them lean on products of matrices, and Apple's library is far faster at these. A product of 500 × 500 takes 5.8 ms here and 0.43 there. The following take three times as long as scipy or more at 500:

| Times scipy | |
| --- | --- |
| 9 to 15 | `expm`, `cholesky`, `cosm` |
| 4 to 6 | `hessenberg`, `qr`, `expm_frechet`, `fractional_matrix_power`, and `lu` and `svd` of complex numbers |
| 3 to 4 | `schur`, `solve`, `inv`, `lu`, `svdvals`, `pinv`, `logm`, `signm`, and `eigh` of complex numbers or of a pair |

## Not here

`scipy.linalg.blas`, `scipy.linalg.lapack` and the functions that look calls up in them, single precision, arrays of objects, and names that scipy has given up.
