# signal

Filters and their design, spectra, windows, peaks, splines and linear systems, as `scipy.signal` and `scipy.signal.windows` have them. Works on [`nd`](../nd) arrays, real or complex, along any axis.

```blood
let low = signal.butter(4, [30.0], fs: .Some(500.0)).sos()
let smooth = signal.sosfiltfilt(low, x)?
let spectrum = signal.welch(smooth, fs: 500.0, nperseg: .Some(250))
let found = signal.find_peaks(smooth.data, height: .Some(signal.Range { least: .All(0.5) }), distance: .Some(50.0))
```

## What differs from scipy

- A design gives zeros, poles and a gain (`Zpk`), and `.ba()` and `.sos()` turn them into the other forms. There is no `output=`.
- Real and complex answers are separate functions: `istft` and `istft_complex`, `spectrogram` and `spectrogram_complex`, `lombscargle` and `lombscargle_amplitude`, `lp2lp` and `lp2lp_complex`, and so on. A complex gain of a `Zpk` is yours to multiply in.
- `lti` and `dlti` are `StateSpace`, `TransferFunction` and `ZerosPolesGain`, with `dt` for steps. `lsim`, `step` and their kin take a `StateSpace`; `bode` and `freqresp` take any of the three. Systems add and multiply by `add`, `mul`, `scale`, `after`, `before` and `beside`.
- Answers keep their axes of length 1, where `lsim` and `step` of scipy drop them.
- `ZoomFFT` is `CZT.zoom`, `firwin_2d(circular=True)` is `firwin_circular`, `choose_conv_method(measure=True)` is `measure_conv_methods`, and `find_peaks_cwt` with a wavelet of your own is `find_peaks_by`.
- A window of your own is `.Given(weights)`. The `_symmetric` names are `.Given(get_window(w, n, false).data)`.
- `cspline1d` and `qspline1d` go through the numbers of a short signal too, and `cspline1d` smooths for every `lamb` above 1/144. scipy misses the first numbers of a signal shorter than about 15, and its answers for `lamb` below 1/24 are of the size of 10³¹.
- `kaiser` and `kaiser_bessel_derived` work for any `beta`. scipy gives `nan` from 710 on.
- `whittaker_henderson` says in a field when lamb is too large for its equations.

## How it was checked

scipy 1.18.1's own tests ran with a recorder around the functions, and more calls were made to reach every option and the edges.

| | scipy's tests | own cases |
| --- | --- | --- |
| recorded | 10,815 | 21,812 |
| same | 10,607 | 21,520 |
| differs, judged for this package or left open | 14 | 281 |
| not offered | 194 | 11 |

"Same" is 9 digits. Where rounding alone moves scipy's answer by more, the check allows that much, and [`main.blood`](../signal_check/main.blood) gives the reason beside each number. 1,858 of the calls are kept as tests in [`signal_check`](../signal_check).

Most of the 281 are three faults: `istft` of more than one dimension returns as many times as the first axis is long, `ShortTimeFFT.istft` from before the signal adds pieces of its end, and `envelope` of a band from 0 loses the rest.

## Speed

Milliseconds for 1,000,000 numbers, the best of several runs, one core, Apple Silicon.

| | Blood | scipy |
| --- | --- | --- |
| `convolve`, 31 taps | 2.7 | 6.7 |
| `fftconvolve` with 250,000 | 33 | 24 |
| `lfilter`, order 4 | 6.5 | 6.9 |
| `sosfiltfilt`, order 8 | 16 | 12 |
| `hilbert` | 23 | 16 |
| `resample_poly`, 3/2 | 16 | 12 |
| `savgol_filter`, 11 | 6.4 | 4.4 |
| `medfilt`, 5 | 14 | 14 |
| `welch`, pieces of 64 | 10 | 213 |
| `stft`, pieces of 64 | 13 | 6.2 |
| `find_peaks` | 5.8 | 2.9 |
| `czt` | 132 | 109 |

`butter` of order 8 takes 0.001 ms against 0.18, `lsim` of 1,000 steps 0.017 against 1.8. Of the 57 functions timed at small, middle and large sizes, the slowest against scipy is `fftconvolve` of 10,000 numbers with 2.7 times its time. [`signal_bench`](../signal_bench) times them.

## What is not here

- `float32` as a type of its own, and whole numbers that wrap round: everything is `f64`.
- Warnings, and with them `BadCoefficients`. `normalize` returns a shorter b when it cuts zeros off its front.
- `wiener` of complex pictures: scipy compares complex variances there, by the real part first.
- `detrend` as a function in `welch`, `csd` and `spectrogram`. `ShortTimeFFT.stft_by` takes one.
- `pass_zero` and `scale` of `firwin_2d`, which change nothing in scipy, and the deprecated `precenter` of `lombscargle`.
