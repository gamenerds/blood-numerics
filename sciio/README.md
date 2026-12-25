# sciio

The files of science that `scipy.io` reads and writes: MATLAB, WAV, Matrix Market, Harwell-Boeing, netCDF 3, Fortran records, ARFF and the save files of IDL. Works on [`nd`](../nd) arrays.

```blood
let a = nd.array([2, 2], [1.0f64, 2.0, 3.0, 4.0])
let bytes = sciio.savemat([sciio.MatVariable { name: "a", value: .Numbers(sciio.reals(a)) }, sciio.MatVariable { name: "title", value: sciio.text("four numbers") }], sciio.SaveMat { do_compression: true })?
let file = sciio.loadmat(bytes)?
let market = sciio.mmwrite(.Dense(sciio.reals(a)))
```

`file.get("a")` has the four numbers again. Everything reads from bytes and writes to bytes; `sciio.read_file(path)` and `sciio.write_file(path, bytes)` do the rest.

| Format | Reads | Writes |
| --- | --- | --- |
| MATLAB, versions 4 to 7.2 | `loadmat`, `whosmat`, `matfile_version`, `varmats_from_mat` | `savemat` |
| WAV, RIFX and RF64 | `read_wav` | `write_wav` |
| Matrix Market | `mmread`, `mminfo` | `mmwrite` |
| Harwell-Boeing | `hb_read` | `hb_write` |
| netCDF 3 | `netcdf_read` | `NetcdfFile.write` |
| Fortran, unformatted | `FortranFile.read_record`, `read_ints`, `read_reals` | `FortranFile.write_record` |
| ARFF | `loadarff` | |
| IDL | `readsav` | |

An array of numbers is a `Numbers`: an `nd.Any`, and the kind that its numbers have in the file, such as `.I16`. A sparse matrix is a `Coo`; `Coo.csr` and `sciio.coo` turn it into one of [`sparse`](../sparse) and back. A file that is broken or cut off is an `Error`.

## Files from strangers

What a file says of itself is not believed. Sizes, axes and structures that its bytes cannot fill are an `Error`, found before much memory is taken. Two things are allowed to grow, up to `limit` bytes for the whole file, 1 GiB unless told otherwise: what packed MATLAB and IDL files unpack to, and the values that several pointers of an IDL file share, which are copied. In proportion to the length of the file there is always a little more room. Numbers of one byte take eight in memory, so the result may be larger than the limit.

```blood
let file = sciio.loadmat(bytes, limit: 50000000)?
```

## What differs from scipy

- Values of a MAT file are a `Mat`: numbers, a sparse matrix, characters, a cell, a structure, an object, a function or something opaque. There are no Python containers, so `struct_as_record` and `simplify_cells` are not here.
- `loadmat` with `mat_dtype` keeps the imaginary parts of complex numbers. scipy drops them.
- `whosmat` lists files with objects of MATLAB's own classes.
- `mmread` refuses a symmetric matrix that is not square. `mmwrite` writes single precision with any number of digits, and matrices without rows.
- `hb_read` reads numbers that touch, as `hb_write` writes them.
- `NetcdfFile.write` puts variables with records behind all others, as the format says.
- Warnings about WAV files are in `Wav.notes`.

Not here: memory maps, packed `.gz` and `.bz2` files, Fortran records of mixed types in one item, the printing of `readsav`, long double.

## How it was checked

scipy 1.18.1's own tests ran with a recorder around the functions. What a file holds is compared to the last bit, and written files byte by byte; packed ones after unpacking.

| | Calls | Same answer | Differs, judged for this package | Not offered here |
| --- | --- | --- | --- | --- |
| From scipy's tests | 1,515 | 1,514 | 0 | 1 |
| Own cases | 29,645 | 29,505 | 140 | 0 |

- The own cases cover all kinds of numbers and all options, and files that were cut, changed, or had bytes lost and doubled. Those are most of them.
- 200,000 more damaged files were read without a stop, none with more than 700 MB of memory.
- scipy's 140: `hb_read` refuses touching numbers (88), `loadmat` drops imaginary parts (20), `netcdf_file` writes a single number over the second record (13) or a byte too many (2), `mmread` takes symmetric matrices that are not square (7), `whosmat` fails on opaque objects (4), damaged files with a negative length are accepted (4), `savemat` fails on an empty text in version 4 (2).
- Not recorded: 152 calls with memory maps, 2 with `simplify_cells`, and damaged files on which scipy itself crashes, never ends, or asks for all memory. 398 more damaged files are left out: Python takes signs like `_` in numbers, `netcdf_file` overlooks a wrong version and negative lengths, or the recording cannot hold the text.

480 of the calls are kept as tests in [`sciio_check`](../sciio_check).

## Speed

Milliseconds, one core, Apple Silicon. The large size is 2,000,000 numbers, the small one 100.

| | Blood, small | scipy, small | Blood, large | scipy, large |
| --- | --- | --- | --- | --- |
| `savemat` | 0.001 | 0.020 | 7.6 | 3.6 |
| `loadmat` | 0.001 | 0.023 | 4.7 | 2.5 |
| `savemat`, packed | 0.008 | 0.053 | 131 | 494 |
| `loadmat`, packed | 0.005 | 0.026 | 106 | 43 |
| `write_wav`, 16 bits | 0.0004 | 0.0025 | 1.6 | 0.3 |
| `read_wav`, 16 bits | 0.0003 | 0.0025 | 2.1 | 0.3 |
| `mmwrite`, sparse | 0.018 | 0.028 | 180 | 220 |
| `mmread`, sparse | 0.003 | 0.17 | 84 | 129 |
| `hb_write` | 0.016 | 0.11 | 310 | 1270 |
| `hb_read` | 0.005 | 0.056 | 110 | 410 |
| `netcdf_file`, write | 0.002 | 0.45 | 3.0 | 5.0 |
| `netcdf_file`, read | 0.0006 | 0.017 | 1.9 | 2.8 |
| `loadarff` | 0.019 | 0.18 | 340 | 1334 |

scipy keeps the samples of a WAV file as they are. Here they become `i64`, which takes longer than the copy.
