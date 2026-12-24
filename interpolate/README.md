# interpolate

Curves and surfaces through points or near them, as `scipy.interpolate` has them. Works on [`nd`](../nd) arrays.

```blood
let x = [0.0f64, 1.0, 2.0, 3.0, 4.0]
let y = nd.list([0.0f64, 0.8, 0.9, 0.1, -0.8])
let at = nd.list([0.5f64, 2.5])
let curve = interpolate.CubicSpline(x, y)?
let slope = curve.at(at, nu: 1)
let area = curve.integrate(0.0, 4.0)
let smooth = interpolate.make_splrep(x, y, s: 0.1)?.spline.at(at)

let grid = interpolate.RegularGridInterpolator.new([[0.0, 1.0], [0.0, 1.0, 2.0]], nd.arange(0.0, 6.0, 1.0).reshape([2, 3]))?
let inside = grid.at(nd.list([0.5f64, 1.5]).reshape([1, 2]))?
```

What is here:

- Pieces of polynomials: `PPoly`, `BPoly`, `NdPPoly`, `CubicSpline`, `CubicHermiteSpline`, `PchipInterpolator`, `Akima1DInterpolator` and `interp1d`.
- B-splines: `BSpline`, `NdBSpline`, `make_interp_spline`, `make_lsq_spline`, `make_smoothing_spline`, `make_splrep`, `make_splprep` and `generate_knots`.
- One polynomial or one fraction: `KroghInterpolator`, `BarycentricInterpolator`, `lagrange`, `pade`, `approximate_taylor_polynomial`, `AAA` and `FloaterHormannInterpolator`.
- Grids and scattered points: `RegularGridInterpolator`, `interpn`, `griddata`, `NearestNDInterpolator`, `LinearNDInterpolator`, `CloughTocher2DInterpolator`, `RBFInterpolator` and `Rbf`.
- FITPACK: `splrep` to `sproot`, `bisplrep`, `bisplev`, and the splines of one variable, of two, and on a sphere.

Values may be `f64` or `fourier.Complex` where scipy takes both.

## What differs from scipy

- `curve(x)` is `curve.at(x)`. Classes with state are made with `.new`. The names that make a `PPoly` in scipy, `CubicSpline` and so on, are functions that return a `PPoly`.
- `extrapolate` is `.Yes`, `.No` or `.Periodic`. `bc_type` is two options, `bc_start` and `bc_end`.
- Points that do not rise, `nan`, and equations without one answer fail with an `interpolate.Error`. Shapes that do not fit stop the program.
- What `full_output` adds is always in the result, and what scipy warns of is there as well: `ier` for FITPACK, `converged` for `make_splrep`.
- `splrep`, `splprep` and `bisplrep` have no `task`. Knots that are given (`t`, `tx`, `ty`) are used as they are.
- Splines on a grid (`RegularGridInterpolator` with `.Cubic` and the like) are solved to the last digits. scipy's default solver stops at 1e-5.
- With `ext: .Const` a derivative is 0 outside of the points. In scipy it runs on.
- `RegularGridInterpolator` and `interpn` take the places as one array with a row for each. `interpolate.coordinates` makes it out of several.
- `LinearNDInterpolator.on` and `CloughTocher2DInterpolator.on` take a `spatial.Delaunay` that is there already.
- A radial function of your own goes to `Rbf.by` and `at_by`.
- To change some options of `RectSphere`, write `RectSphere { s: 1.0, ..RectSphere.plain() }`.

## How it was checked

scipy 1.18.1's own tests ran with a recorder around the functions, and cases of our own were recorded the same way. All the calls were made again here:

| | Calls | Same answer | scipy's own answer is wrong or left open | Not offered here |
| --- | --- | --- | --- | --- |
| From scipy's tests | 8,863 | 8,824 | 28 | 11 |
| Cases of our own | 20,361 | 20,211 | 150 | 0 |

"Same" means to about 9 digits. These functions are compared less exactly, each with its reason in [`judge.blood`](../interpolate_check/judge.blood):

- `make_smoothing_spline`: 8 digits with `lam`, 5 where it looks for `lam` itself.
- Polynomials and fractions through many points, radial functions, poles and roots: ten times as far as scipy's own answer moves when the last digit of the points changes.
- `splev` and `spalde` outside of the points: 7 digits.
- Numbers close to 0 on a curve: 14 digits of the largest one.
- 323 calls for splines on a grid are compared with what scipy answers with its direct solver.

Where scipy is wrong or the answer is open:

- 67 derivatives outside of the points with `ext=3`, which run on where `derivative()` gives 0.
- 47 fractions of `AAA`, where several choices of points are within the tolerance.
- 30 lists of poles and residues of `FloaterHormannInterpolator`, with infinite poles that rounding makes finite.
- 7 calls of `LSQUnivariateSpline.set_smoothing_factor`, which lose the given knots.
- 7 fits and 2 surfaces of triangles that the last digit of the points settles.
- 5 closed curves of `make_interp_spline` that lose their imaginary part, 4 fits of `make_splrep` and `make_splprep` with a turned comparison, 4 matrices of `NdBSpline.design_matrix` without their last columns, 3 of `InterpolatedUnivariateSpline` for points in two dimensions, and 2 of `PPoly.from_spline` for several curves.

The 11 not offered: `construct_fast` (6), `float32` (4) and `interpn` with `splinef2d` on complex numbers (1). 1,340 of the calls are kept as tests in [`interpolate_check`](../interpolate_check).

## Speed

Milliseconds, the best of two rounds, one core, Apple Silicon. The two took turns on a machine that was busy with other work, so compare the columns and not the numbers alone.

| | Size | Blood | scipy |
| --- | --- | --- | --- |
| `CubicSpline` | 100 | 0.004 | 0.062 |
| | 10,000 | 0.47 | 0.33 |
| | 1,000,000 | 52 | 30 |
| `make_interp_spline` | 100 | 0.013 | 0.031 |
| | 10,000 | 1.4 | 0.69 |
| | 1,000,000 | 136 | 94 |
| `BSpline.at`, 1,000 knots | 100 | 0.030 | 0.020 |
| | 10,000 | 3.2 | 1.6 |
| | 1,000,000 | 289 | 248 |
| `PPoly.at`, 1,000 knots | 10,000 | 0.27 | 0.22 |
| | 1,000,000 | 27 | 32 |
| `make_smoothing_spline` | 1,000 | 2.7 | 234 |
| | 10,000 | 26 | 2124 |
| `make_lsq_spline` | 1,000 | 0.12 | 1.0 |
| | 10,000 | 1.1 | 86 |
| `make_splrep`, s = n / 100 | 1,000 | 15 | 71 |
| `splrep`, s = n / 100 | 100 | 0.12 | 0.074 |
| | 10,000 | 24 | 128 |
| `AAA` | 1,000 | 1.7 | 3.7 |
| | 10,000 | 16 | 22 |
| `RegularGridInterpolator`, linear, 100 × 100 | 10,000 | 0.76 | 0.46 |
| | 1,000,000 | 82 | 83 |
| `RegularGridInterpolator`, cubic, n × n | 100 | 0.54 | 9.0 |
| | 500 | 7.0 | 431 |
| `griddata`, linear | 1,000 | 3.0 | 5.2 |
| | 10,000 | 85 | 73 |
| `griddata`, cubic | 10,000 | 89 | 80 |
| `RBFInterpolator` | 500 | 18 | 14 |
| | 2,000 | 698 | 585 |
| `RBFInterpolator`, 20 neighbours | 10,000 | 117 | 188 |
| `Rbf` | 500 | 11 | 9.9 |
| | 2,000 | 435 | 177 |
| `RectBivariateSpline`, n × n | 500 | 7.3 | 12 |
| `RectBivariateSpline`, n × n, s = n | 500 | 430 | 319 |
| `SmoothBivariateSpline`, s = n / 100 | 2,000 | 1.4 | 1.1 |

scipy leads by 2.5 times at most in what was timed, in `Rbf` with 2,000 points, where it hands the equations to a tuned library. All 27 functions with their sizes are in [`bench.blood`](../interpolate_check/bench.blood): `interpolate_check bench 1` to `bench 4`.

## Not here

- `interp2d`, which scipy itself has taken out, and the old names of modules (`fitpack`, `polyint` and so on).
- `construct_fast`: write the struct. `check_finite`, `copy`, `quiet` and `validate_input`: the checks are always made.
- `solver` and `solver_args` for splines on a grid. `extrapolate` of `NdBSpline.design_matrix`, which scipy does not use.
- `BivariateSpline` made from nothing, and a `norm` of your own for `Rbf`.
- `float32`, objects, masked arrays and printing while it works.
