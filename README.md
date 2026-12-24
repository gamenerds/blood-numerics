# blood-numerics

Five small numerical packages for [Blood](https://github.com/anomalyco/blood), in Blood alone: no C, no Python. Each follows one part of a well-known library and is checked against its results.

**Early.** They cover only what is listed here. They are not numpy, scipy, scikit-image or OpenCV, and have no link with those projects.

| Package | What it does | Follows | Licence |
| --- | --- | --- | --- |
| [`nprand`](nprand) | Random numbers: the same seed gives the same numbers as numpy | `numpy.random.default_rng` | BSD-3-Clause, MIT |
| [`fourier`](fourier) | Fourier transforms of any length, in 1D and 2D | `numpy.fft` | BSD-3-Clause |
| [`curves`](curves) | Smooth curves through points | scipy's `PchipInterpolator`, `CubicSpline` | BSD-3-Clause |
| [`mcubes`](mcubes) | A mesh of the surface in a volume | scikit-image's `marching_cubes` | BSD-3-Clause |
| [`raster`](raster) | Lines, polygons, blur, resize, warps, distances | OpenCV's `imgproc` | Apache-2.0 |

## Install

```sh
blood pkg add github:gamenerds/blood-numerics@v0.1.0 --path nprand --name nprand
blood pkg lock
```

The other four work the same way. `fourier` and `raster` use several cores, so they also want `--caps Scheduler`.

Tested with Blood 0.0.20 and 0.0.21 on macOS (Apple Silicon).

## Tests

```sh
blood check
blood test raster
```

The tests are ported from the libraries, for the calls that exist here, or compare with numbers those libraries gave.
