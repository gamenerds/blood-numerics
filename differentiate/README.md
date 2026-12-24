# differentiate

Derivatives by finite differences that choose their own steps and tell their error, as `scipy.differentiate` has them. Works on [`nd`](../nd) arrays.

```blood
let slope = differentiate.derivative({ x => std.f64.exp(x) }, 1.0)
// slope.df is e, slope.error what it may be off by
let j = differentiate.jacobian({ x, out =>
    out[0] = x[0] * x[0] * x[1]
    out[1] = 5.0 * x[0] + std.f64.sin(x[1])
}, 2, [1.0, 2.0])
```

`derivative_of_many` is for a function that gives several numbers, `derivative_while` shows each iteration to a function of yours that may stop it, and `hessian` gives second derivatives.

## What differs

- `derivative` takes one point a call. scipy takes arrays of points, steps, directions and arguments.
- `atol` and `rtol` are options, not a dictionary `tolerances`.
- `hessian` takes a step for each unknown if you like. scipy refuses that.
- The weights of the points come from a formula and are exact to the last digits. scipy solves a system of equations for them that loses digits with a high order or a large `step_factor`. For the derivative of exp at 1 with `order: 20` and `step_factor: 4.0`, scipy reports success and an error of 9e-10, and is off by 3.3.

## How it was checked

The problems of scipy 1.18.1's own tests, and more, were written down by name on both sides, and the answers compared: values, errors, states and counts.

| | Calls | Same | scipy's weights are off |
| --- | --- | --- | --- |
| From scipy's tests | 175 | 173 | 2 |
| More cases | 639 | 580 | 59 |

For the 61, scipy was run once more with exact weights, and then the answers agree. The errors are differences of nearly equal numbers, so how far scipy's own answers move with other rounding errors was measured for each case, and ten times that is allowed. 116 of the calls are kept as tests in [`differentiate_check`](../differentiate_check).

## What is not here

`float32` and array API backends.

## Speed

Milliseconds, the best of some runs, one core, Apple Silicon. The functions of scipy's side are Python with numpy.

| | Blood | scipy |
| --- | --- | --- |
| `derivative` | 0.0003 | 0.21 |
| `jacobian`, 2 / 10 / 40 unknowns | 0.001 / 0.009 / 0.13 | 0.28 / 0.30 / 0.77 |
| `hessian` | 0.013 / 0.49 / 11 | 1.2 / 6.5 / 72 |
