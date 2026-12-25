# cluster

k-means and trees of clusters, as `scipy.cluster.vq` and `scipy.cluster.hierarchy` have them. Works on [`nd`](../nd) arrays, with the distances of [`spatial`](../spatial) and the generators of [`nprand`](../nprand).

```blood
let points = nd.array([6, 2], [0.0f64, 0.0, 0.0, 1.0, 1.0, 0.0, 9.0, 9.0, 9.0, 8.0, 8.0, 9.0])
let tree = cluster.linkage(points, method: .Ward)?
let groups = cluster.fcluster(tree, 2.0, criterion: .Maxclust)
let rng = nprand.default_rng(1)
let book = cluster.kmeans(points, 2, mut rng).codebook
```

`groups` is 1 1 1 2 2 2, and `book` has the two middles.

## What differs from scipy

- `kmeans_from` and `kmeans2_from` start at codes that are given. `kmeans` and `kmeans2` take the number of clusters and a generator, and give scipy's result for the same `np.random.default_rng` seed. The older `np.random.RandomState` seeds are not taken.
- `kmeans2(minit: .Random)` of points with more columns than there are points needs singular vectors, whose signs are free. The draws there are not those of scipy, but have the same distribution.
- `cophenet_with` compares a tree with distances. `dendrogram_by` takes the functions for names and colours; the palette is an option of `dendrogram` instead of a global. `Drawing` also has the contraction marks.
- `to_tree` returns the list of all clusters, with the root as the last. Their children are places in the list.
- `DisjointSet` holds the numbers 0 to n - 1.
- `cut_tree` with a list is right for cuts before the first merge, where scipy returns zeros. `is_isomorphic` compares all groups, not only those next to each other.
- A tree that does not hold together is refused with an `assert`; `is_valid_linkage` says so before. Warnings are fields (`Groups.missing`) or left out.

Not here: `py_vq` (deprecated in scipy), drawing with matplotlib, `float32`.

## How it was checked

scipy 1.18.1's own tests ran with a recorder around the functions. Of the 450 recorded calls, 439 give the same answer, 10 cannot be asked here (`RandomState` seeds, tables of whole numbers, the global palette), and one is the draw with free signs. The calls of its `DisjointSet` tests do not say which sets were joined before, so they are left out and replaced by own cases.

10,951 own cases cover all methods, metrics, criteria and options, with ties, equal points and trees of two points. 10,819 agree. 130 calls of `cut_tree` and one of `is_isomorphic` differ and were judged for this package, and in one Ward linkage equal distances are told apart only by rounding. A part of the calls is kept as tests in [`cluster_check`](../cluster_check).

## Speed

Milliseconds, one core, Apple Silicon.

| | Blood | scipy |
| --- | --- | --- |
| `vq`, 100,000 × 3, 50 codes | 9.7 | 7.6 |
| `vq`, 20,000 × 64, 100 codes | 10 | 4.9 |
| `linkage` of 500 points, average | 0.6 | 1.0 |
| `linkage` of 3,000 points, average | 34 | 46 |
| `linkage` of 3,000 points, centroid | 66 | 48 |
| `optimal_leaf_ordering` of 500 points | 28 | 56 |
| `cut_tree` of 3,000 points | 5.9 | 71 |
