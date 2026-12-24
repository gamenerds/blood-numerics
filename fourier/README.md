# fourier

Fourier transforms of any length. Good for lengths made of small prime factors; a large prime factor `p` costs about `n * p` steps.

```blood
let x = [fourier.complex(1.0, 0.0), fourier.complex(2.0, 0.0), fourier.complex(3.0, 0.0)]
let z = fourier.fft(x)
let back = fourier.ifft(z)
```

`fft`, `ifft`, `fft2`, `ifft2` scale as numpy does by default: nothing forwards, `1 / n` backwards. `Plan.new(n)` keeps what is worked out for a length, for many transforms of it. `frequency(i, n)` is `n * fftfreq(n)[i]`.

Results agree with numpy to rounding, not bit by bit. Not here: transforms for real numbers alone, more than two dimensions, `norm`, single precision.
