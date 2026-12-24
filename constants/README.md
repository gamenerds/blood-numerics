# constants

Constants of physics and units of measurement, as `scipy.constants` has them.

```blood
let energy = constants.electron_mass * constants.c * constants.c
let feet = 100.0 / constants.foot
let mass = constants.constant("proton mass")?
let boiling = constants.convert_temperature(100.0, .Celsius, .Fahrenheit)
```

All constants and units of scipy have the same names and are in SI units: `constants.mile` is a mile in metres. `physical_constants` holds the 445 entries that CODATA gave from 2002 to 2022, with value, unit and uncertainty. `constant`, `value`, `unit` and `precision` find one by its name, and `find` lists the names that hold a text.

## What differs from scipy

- `Constant.current` is false for an entry that CODATA 2022 does not have any more. scipy gives a `ConstantWarning` for some of these.
- `convert_temperature`, `lambda2nu` and `nu2lambda` take one number. For an array, use `a.map`.

## How it was checked

All 145 calls that scipy 1.18.1's own tests make give the same answer, and so do 2,088 own cases: every constant, every unit, every entry of CODATA with each of its functions, and all pairs of temperature scales. Answers are the same to a share of 4e-16. A part of the calls is kept as tests in [`constants_check`](../constants_check).
