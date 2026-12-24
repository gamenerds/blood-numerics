# blood-numerics

Numerical packages for [Blood](https://github.com/anomalyco/blood), in Blood alone: no C, no Python. Only the optional [`accel`](accel) calls a system library. Each follows a well-known library or a part of it and is checked against its results.

They are not numpy, scipy, scikit-image or OpenCV, and have no link with those projects. Each README says what is missing and how the package was checked.

| Package | What it does | Follows | Licence |
| --- | --- | --- | --- |
| [`nd`](nd) | Arrays of any number of dimensions: maths, statistics, sorting, linear algebra, files | `numpy` | BSD-3-Clause |
| [`ndimage`](ndimage) | Filters, warps, morphology and measurements in any number of dimensions | `scipy.ndimage` | BSD-3-Clause |
| [`skimage`](skimage) | Image processing, from colours to segmentation | scikit-image | BSD-3-Clause and others, see its `LICENSE` |
| [`linalg`](linalg) | Linear algebra on plain lists | `numpy.linalg` | BSD-3-Clause |
| [`accel`](accel) | `linalg` on Apple's Accelerate library, for macOS | `numpy.linalg` | BSD-3-Clause |
| [`nprand`](nprand) | Random numbers: the same seed gives the same numbers as numpy | `numpy.random` | BSD-3-Clause, MIT, NCSA |
| [`fourier`](fourier) | Fourier transforms of any length, in 1D and 2D | `numpy.fft` | BSD-3-Clause |
| [`curves`](curves) | Smooth curves through points | scipy's `PchipInterpolator`, `CubicSpline` | BSD-3-Clause |
| [`mcubes`](mcubes) | A mesh of the surface in a volume | scikit-image's `marching_cubes` | BSD-3-Clause |
| [`raster`](raster) | Lines, polygons, blur, resize, warps, distances | OpenCV's `imgproc` | Apache-2.0 |

## Install

```sh
blood pkg add github:gamenerds/blood-numerics@v0.2.0 --path nd --name nd --caps Scheduler
blood pkg lock
```

The others work the same way. `curves`, `linalg`, `mcubes` and `nprand` do not need `--caps Scheduler`. `accel` needs `allow_ffi: true`.

Tested with Blood 0.0.22 on macOS (Apple Silicon).

## Tests

```sh
blood check
blood test raster
```

The tests are ported from the libraries, for the calls that exist here, or compare with numbers those libraries gave. The recorded calls in `nd_check` and `image_check` come from the tests of numpy, scipy and scikit-image, under the licences in [`nd`](nd/LICENSE), [`ndimage`](ndimage/LICENSE) and [`skimage`](skimage/LICENSE).
