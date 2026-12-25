# sparse

Matrices that are mostly zero, and graphs: `scipy.sparse` and `scipy.sparse.csgraph`.

```blood
let a = sparse.csr<f64>(3, 3, [0, 2, 3, 4], [0, 2, 1, 0], [1.0, 2.0, 3.0, 4.0])
let b = a.matmul(a.t()).add(sparse.eye_csr(3))                           // a @ a.T + eye_array(3)
let c = sparse.coo<f64>([3, 3], [[0, 1, 1], [1, 2, 2]], [1.0, 2.0, 0.5]).to_csr()
let part = a.slice(.All, .From(1))                                // a[:, 1:]
let way = sparse.dijkstra(c, sparse.Search { indices: .Some([0]), return_predecessors: true })?
sparse.connected_components(c, true).n_components                        // 3
```

What is here: seven formats of `f64`, `i64`, `bool` and `fourier.Complex` numbers with conversions among them (`Csr`, `Csc`, `Bsr`, `Dia`, `Lil`, `Dok`, and `Coo` of any number of dimensions), arithmetic, comparisons, products, sums and extremes, indexing and assignment, constructors and blocks, random arrays, `.npz` files, and all of `csgraph` but its masked arrays. Solvers are in `sparselinalg`.

## What differs from SciPy

- The names are those of the arrays (`csr_array`), not of the matrices (`csr_matrix`): `multiply` goes element by element and `matmul` is the product.
- `a + b` is `a.add(b)`, `a * 2` is `a.scale(2.0)`, `a / 2` is `a.shrink(2.0)`, `a < b` is `a.is(.Less, b)`. With a full array the name ends in `_dense`, with axes in `_axis` or `_axes`.
- `a[rows, cols]` is `a.slice(...)` for cuts and `a.pick(...)` for lists and marks; `a[...] = x` is `a.put(...)`.
- `Csr` and `Csc` are kept in order without doubles, and assigning 0 stores nothing. A transposed or converted array is a copy.
- Places are `u64`. In lists of predecessors, `NO_NODE` (-9999) stands for none.
- Graphs are always `Csr`; `csgraph_from_dense` makes one from a full array. `dijkstra` with `min_only` is `dijkstra_min_only`. The Laplacian with `form="function"` or `"lo"` is `laplacian_operator`.
- `dijkstra` fails with `NegativeCycle` when a start leads to a negative cycle, an edge below 0 from a node to itself among them; SciPy never comes back. With weights below 0 but no such cycle its answer is right.
- `min_weight_full_bipartite_matching` holds for weights up to the end of the range. Near 1e308 SciPy's can be wrong or never come back.
- `reverse_cuthill_mckee` takes nodes of the same degree by their numbers. SciPy's order among them depends on the machine.
- Shapes that do not fit stop the program. A negative cycle, a missing full matching and a broken file are failures to catch.

## How it was checked

SciPy 1.18.1's own tests ran with a recorder around its functions, methods and operators; cases of their own cover every method in every format and every graph function, with empty, full, badly scaled, `nan` and infinite input. All the calls were made again here:

| | Calls | Same answer | Differs, judged for this package | Not offered here |
| --- | --- | --- | --- | --- |
| From SciPy's tests | 19,597 | 18,834 | 0 | 763 |
| Cases of their own | 46,252 | 45,775 | 459 | 18 |

- "Same" means to about 9 digits, and to 8 for `laplacian`, where SciPy takes a node's own edge off its sum again. Where only the choice of stored zeros differs, the full arrays are compared.
- SciPy's 459: comparisons and extremes with `nan`, `argmax` with `explicit`, complex numbers divided by 0, and a `coo_array` of one row times a vector.
- Not offered: questions about types (`issparse` and the like), numbers of other kinds than the four, `out`, a complex exponent, whole numbers cut in place by `/=`, and random arrays without a known seed.
- Not recorded: calls that raise an error, except for negative cycles and missing matchings.

About 3,200 of the calls are kept as tests in [`sparse_check`](../sparse_check).

## Speed

Milliseconds on one core, the best of several, on an Apple Silicon laptop. The matrices have 3,000 rows and about 33,000 numbers, and 60,000 rows and about 960,000 numbers.

| | Blood, 3,000 | SciPy | Blood, 60,000 | SciPy |
| --- | --- | --- | --- | --- |
| times a vector | 0.015 | 0.020 | 0.65 | 0.75 |
| product | 2.8 | 1.8 | 129 | 115 |
| sum of two | 0.30 | 0.21 | 11.8 | 9.9 |
| `coo` to `csr` | 0.14 | 0.11 | 4.7 | 4.0 |
| half of the columns | 0.17 | 0.10 | 9.7 | 5.6 |
| `vstack` | 0.15 | 0.05 | 2.8 | 1.4 |
| `find` | 0.24 | 0.10 | 7.5 | 3.3 |
| `dijkstra` from one node | 0.25 | 0.35 | 20.9 | 19.8 |
| `bellman_ford` from one node | 0.35 | 122 | | |
| `minimum_spanning_tree` | 0.54 | 2.2 | 25 | 103 |
| `connected_components`, weak | 0.24 | 0.17 | 13.1 | 7.3 |
| `maximum_flow` | 2.4 | 2.4 | 104 | 102 |
| `floyd_warshall`, 600 nodes | 71 | 115 | | |

`bellman_ford` stops when a round changes nothing; SciPy does as many rounds as there are nodes. At 100 rows every call measured is faster here, since SciPy's take some microseconds to start.
