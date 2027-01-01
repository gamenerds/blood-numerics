# blood-numerics

Numerical packages for [Blood](https://github.com/anomalyco/blood), in Blood alone: no C, no Python. Only the optional [`accel`](accel) calls a system library. Each follows a well-known library or a part of it and is checked against its results.

They are not numpy, scipy, scikit-image or OpenCV, and have no link with those projects. Each README says what is missing and how the package was checked.

| Package | What it does | Follows | Licence |
| --- | --- | --- | --- |
| [`nd`](nd) | Arrays of any number of dimensions: maths, statistics, sorting, linear algebra, files | `numpy` | BSD-3-Clause |
| [`ndimage`](ndimage) | Filters, warps, morphology and measurements in any number of dimensions | `scipy.ndimage` | BSD-3-Clause |
| [`signal`](signal) | Filters and their design, spectra, windows, peaks, linear systems | `scipy.signal` | BSD-3-Clause |
| [`scilinalg`](scilinalg) | Factors, equations and functions of matrices | `scipy.linalg` | BSD-3-Clause |
| [`sparse`](sparse) | Matrices that are mostly zero, and graphs | `scipy.sparse`, `csgraph` | BSD-3-Clause |
| [`sparselinalg`](sparselinalg) | Equations, eigenvalues and singular values of large sparse matrices | `scipy.sparse.linalg` | BSD-3-Clause |
| [`optimize`](optimize) | Minima, roots, fits, linear programs, assignment, global searches | `scipy.optimize` | BSD-3-Clause and others, see its `LICENSE` |
| [`integrate`](integrate) | Integrals, sums and differential equations | `scipy.integrate` | BSD-3-Clause |
| [`differentiate`](differentiate) | Derivatives by finite differences | `scipy.differentiate` | BSD-3-Clause |
| [`interpolate`](interpolate) | Curves and surfaces through points or near them | `scipy.interpolate` | BSD-3-Clause |
| [`stats`](stats) | Distributions, tests, estimates, even points, samplers | `scipy.stats` | BSD-3-Clause |
| [`special`](special) | Gamma, Bessel, elliptic, hypergeometric and other functions | `scipy.special` | BSD-3-Clause, BSL-1.0 and others, see its `LICENSE` |
| [`spatial`](spatial) | Distances, neighbours, hulls, triangulations, rotations | `scipy.spatial` | BSD-3-Clause, Qhull |
| [`cluster`](cluster) | k-means and trees of clusters | `scipy.cluster` | BSD-3-Clause, MIT |
| [`sciio`](sciio) | MATLAB, WAV, Matrix Market, netCDF 3 and other files | `scipy.io` | BSD-3-Clause, MIT and others, see its `LICENSE` |
| [`constants`](constants) | Constants of physics and units | `scipy.constants` | BSD-3-Clause |
| [`skimage`](skimage) | Image processing, from colours to segmentation | scikit-image | BSD-3-Clause and others, see its `LICENSE` |
| [`linalg`](linalg) | Linear algebra on plain lists | `numpy.linalg` | BSD-3-Clause |
| [`accel`](accel) | `linalg` on Apple's Accelerate library, for macOS | `numpy.linalg` | BSD-3-Clause |
| [`nprand`](nprand) | Random numbers: the same seed gives the same numbers as numpy | `numpy.random` | BSD-3-Clause, MIT, NCSA |
| [`fourier`](fourier) | Fourier, cosine, sine and Hankel transforms of any length | `numpy.fft`, `scipy.fft` | BSD-3-Clause |
| [`curves`](curves) | Smooth curves through points | scipy's `PchipInterpolator`, `CubicSpline` | BSD-3-Clause |
| [`mcubes`](mcubes) | A mesh of the surface in a volume | scikit-image's `marching_cubes` | BSD-3-Clause |
| [`raster`](raster) | Lines, polygons, blur, resize, warps, distances | OpenCV's `imgproc` | Apache-2.0 |

## Install

Blood 0.0.22 or newer is needed. If yours is older by default, write `toolchain: "0.0.23"` in your `package.blood`.

`linalg`, `nprand`, `curves`, `mcubes` and `constants`:

```sh
blood pkg add github:gamenerds/blood-numerics@v0.3.2 --path linalg --name linalg
blood pkg lock
```

`fourier` and `raster` use many cores and want `--caps Scheduler` as well. `accel` wants `--allow-ffi`.

The others stand on packages here that use many cores, and Blood asks you to allow each. For `nd`, put this in your `package.blood` and run `blood pkg lock`:

```blood
deps: [
    Dep { name: "nd", source: .Git { url: "https://github.com/gamenerds/blood-numerics.git", tag: "v0.3.2", path: "nd" }, caps: [.Scheduler] }
]
grants: [
    Grant { via: ["nd", "fourier"], caps: [.Scheduler] }
]
```

Each package wants a line in `grants` for each of these, with `via` from the package down to it:

| Package | Grants |
| --- | --- |
| `nd` | `fourier` |
| `ndimage` | `nd`, `fourier` |
| `skimage` | `nd`, `ndimage`, `fourier` |
| `signal` | `nd`, `fourier`, `ndimage`, `scilinalg`, `special` |
| `scilinalg` | `nd`, `fourier` |
| `sparse` | `nd`, `fourier` |
| `sparselinalg` | `nd`, `fourier`, `sparse`, `scilinalg` |
| `optimize` | `nd`, `scilinalg`, `sparse`, `spatial`, `special`, `fourier` through `nd` |
| `integrate` | `nd`, `fourier`, `special` |
| `differentiate` | `nd`, `fourier` through `nd` |
| `interpolate` | `nd`, `fourier`, `scilinalg`, `sparse`, `spatial`, `special` |
| `stats` | `nd`, `fourier`, `scilinalg`, `special`, `integrate`, `optimize`, `interpolate`, `spatial`, `sparse` through `optimize` |
| `special` | `nd`, `fourier` |
| `spatial` | `nd`, `fourier` through `nd` |
| `cluster` | `nd`, `spatial`, `fourier` through `nd` |
| `sciio` | `nd`, `fourier`, `sparse` |

For `cluster`, "`fourier` through `nd`" is `via: ["cluster", "nd", "fourier"]`. `sciio` reads and writes files and wants `caps: [.Scheduler, .Fs]`. If a line is missing, `blood pkg lock` prints it.

If your own `package.blood` has a `caps:` line, it needs `.Scheduler` too, or `blood pkg lock` refuses.

Tested with Blood 0.0.23 on macOS (Apple Silicon).

## Tests

```sh
blood check
blood test raster
```

The tests are ported from the libraries, for the calls that exist here, or compare with numbers those libraries gave. The recorded calls in the `_check` packages come from the tests of numpy, scipy and scikit-image, under the licences of the packages that they check. They are a part of all recordings, which are too large to keep here, so the larger counts in the READMEs cannot be repeated from this repository alone.

## License

Each package keeps its upstream license in `<pkg>/LICENSE`. See [`LICENSE`](LICENSE) for the full overview and the MIT license covering original repository-level glue, tooling, and documentation.
