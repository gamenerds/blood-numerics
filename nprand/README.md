# nprand

The random numbers of `numpy.random.default_rng(seed)`: PCG64, seeded the same way, so the same seed gives the same numbers.

```blood
let g = nprand.default_rng(42)
let a = g.random()                  // 0.7739560485559633
let b = g.normal(0.0, 1.0)
let c = g.integers(0, 10)
let d = g.sample(100, 5)            // five different numbers below 100
```

| Here | numpy |
| --- | --- |
| `random`, `uniform` | the same names |
| `standard_normal`, `normal` | the same names |
| `standard_normal_f32` | `standard_normal(dtype=float32)` |
| `exponential` | the same name |
| `integers(low, high)` | `integers(low, high)`, for ranges narrower than 2^32 |
| `choice(shares)` | `choice(n, p=shares)`, one at a time |
| `sample(n, count)` | `choice(n, count, replace=False)` |
| `SeedSequence.new`, `words` | `SeedSequence(entropy)`, `generate_state` |

Not here: the other distributions, `shuffle`, `permutation`, spawning of seeds, other bit generators. Not for secrets.
