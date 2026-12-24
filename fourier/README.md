# fourier

Fourier transforms of any length. Lengths made of small prime factors are fastest. One with a large prime factor takes about three times as long as its neighbours.

```blood
let x = [fourier.complex(1.0, 0.0), fourier.complex(2.0, 0.0), fourier.complex(3.0, 0.0)]
let z = fourier.fft(x)
let back = fourier.ifft(z)
```

`fft`, `ifft`, `fft2`, `ifft2` scale as numpy does by default: nothing forwards, `1 / n` backwards. `rfft` and `irfft` are for real numbers. `Plan.new(n)` and `RealPlan.new(n)` keep what is worked out for a length, for many transforms of it, and `par_run` and the `par_*_batch` calls use many cores. `frequency(i, n)` is `n * fftfreq(n)[i]`.

Results agree with numpy to rounding, not bit by bit. Not here: more than two dimensions ([`nd`](../nd) has them), `norm`, single precision.

## The other transforms of scipy

```blood
let y = fourier.dct([1.0f64, 2.0, 3.0, 4.0])
let same = fourier.idct(y)
let slope = fourier.diff([0.0f64, 1.0, 0.0, -1.0], 1, 2.0 * std.f64.PI)
```

- `dct`, `idct`, `dst`, `idst` of the types 1 to 4, with the norms `.Backward`, `.Ortho` and `.Forward`. `TrigPlan` keeps what is worked out for a length.
- `fht`, `ifht` and `fhtoffset`, the fast Hankel transform of `scipy.fft`.
- `diff`, `tilbert`, `itilbert`, `hilbert`, `ihilbert`, `cs_diff`, `sc_diff`, `ss_diff`, `cc_diff` and `shift` of `scipy.fftpack`, for one period of a function. `rfft_packed` and `irfft_packed` have the order of its `rfft`.
- `next_fast_len` and `prev_fast_len`.

[`nd`](../nd) has them for arrays, over one axis or several: `dct`, `dctn`, `fht`, `hfftn` and the others. Not here: backends, numbers of workers and `complex64`.

13,650 calls that scipy 1.18.1's own tests make, and 5,223 own cases, give the same answer: to 9 digits, and to 5 where scipy worked in single precision. Derivatives of functions that are 0 there are compared by their distance. A part is kept as tests in [`scifft_check`](../scifft_check).

Microseconds, one core, Apple Silicon:

| | Blood | scipy |
| --- | --- | --- |
| `dct`, 64 numbers | 0.6 | 2.1 |
| `dct`, 1,000 | 6.8 | 4.0 |
| `dct`, 1,000,000 | 9,100 | 6,600 |
| `dct`, 1,021, a prime | 86 | 23 |
| `dct` of type 1, 1,000 | 48 | 13 |
| `dct` of type 1, 1,000,000 | 63,000 | 15,500 |
| `fht`, 1,000 | 54 | 68 |
| `diff`, 1,000 | 12 | 5.5 |
| `diff`, 1,021 | 170 | 40 |
| `nd.dctn`, 512 × 512 | 2,300 | 680 |
| `nd.dctn`, 1000 × 777 | 20,000 | 3,700 |
| `nd.hfft2`, 512 × 512 | 11,500 | 3,100 |
| `nd.hfft2`, 1000 × 777 | 59,000 | 11,500 |

scipy is more than three times as fast for lengths with a large prime factor, which type 1 of 1,000 numbers has inside (999 = 27 · 37), and for pictures, where it does several columns at once.
