# spatial

Distances, nearest neighbours, convex hulls, triangulations, Voronoi diagrams and rotations, as `scipy.spatial`, `scipy.spatial.distance` and `scipy.spatial.transform` have them. Works on [`nd`](../nd) arrays. All three are one package with one flat list of names.

```blood
let g = nprand.default_rng(1)
let points = nd.zeros([200, 2])
for i in 0..400 { points.data[i] = g.random() }

let tree = spatial.KDTree.new(points)
let near = tree.query(nd.array([1, 2], [0.5, 0.5]), 3)
let far = spatial.pdist(points, .Cityblock).max()
let hull = spatial.ConvexHull.new(points)?
let t = spatial.Delaunay.new(points)?
let inside = t.find_simplex(nd.array([2, 2], [0.5, 0.5, 3.0, 3.0]))
let turn = spatial.Rotation.from_euler("z", nd.scalar(90.0), true)
let v = turn.apply(nd.list([1.0, 0.0, 0.0]))
```

`near.d` and `near.i` are the distances and the rows of the three nearest points. The hulls are a port of Qhull and take Qhull's options as text: `HullOptions { qhull_options: .Some("QJ") }`.

## What differs from scipy

- A metric is an enum: `.Minkowski(3.0)`, `.Seuclidean(variances)`, `.Mahalanobis(vi)`. For a function of your own there are `pdist_by` and `cdist_by`.
- `KDTree`: `query_ranks` takes a list of ranks, `query_ball_count` gives the numbers alone, `count_weighted` takes weights, and `nodes` is the tree itself. `query_pairs` gives an array with two columns.
- `Slerp` and `RotationSpline` are called with `at`. The spline's derivatives are `rate` and `acceleration`. `settled` says whether its search for the rates came to an end.
- `Rotation` and `RigidTransform` have `mul` and `pow` for the operators, and `slice`, `take`, `compress` and `put` for the brackets.
- `HalfspaceIntersection.dual_facets` may have rows of different lengths. `dual_vertices` is in rising order.
- Areas and volumes are right after `add_points`. scipy counts some facets with the area they had before they grew.
- There are no warnings.

## How it was checked

scipy 1.18.1's own tests ran with a recorder around the functions, and more cases were written for what they do not reach: each option, larger sizes, points on grids, repeated points, badly scaled ones, `nan` and `inf`.

| | Calls | Same | scipy is wrong | Not offered | Different |
| --- | --- | --- | --- | --- | --- |
| scipy's tests | 15,970 | 15,794 | 148 | 28 | 0 |
| Other cases | 16,264 | 15,772 | 418 | 68 | 6 |

Hulls are compared by what is fixed: the corners, the planes, the volume, that every point is inside, that neighbours fit. The order of the facets and the way tied points are split are free.

Where scipy is wrong it is, among other things: the areas after `add_points`; `add_points` for points of a grid, which stops with an error; `vertex_to_simplex` for points in `coplanar`; `RigidTransform ** n`, which rounds `n` to single precision; `align_vectors` for nearly opposite vectors.

The six different ones:

- Four triangulations of tied points in four dimensions that grew through `add_points`. The simplices fill more than the hull. Qhull's way of splitting tied points has this limit; `restart` builds from all points at once and avoids it.
- One triangulation in three dimensions, grown the same way, of clumps whose coordinates range from 10⁻⁷ to 10⁴. It fills 0.2 % too much.
- One Voronoi diagram of points on a grid with the options "Q1 Q4 Qbb", where the last bit of an angle decides what is merged.

918 of the calls are kept as tests in [`spatial_check`](../spatial_check).

## Speed

Milliseconds, the best of several runs, one core, Apple Silicon.

| | Blood | scipy |
| --- | --- | --- |
| `cdist`, 2,000 × 2,000 points, 3 numbers each | 7.4 | 5.9 |
| `cdist`, the same with 40 numbers each | 40 | 42 |
| `cdist`, Minkowski with p = 3, 40 numbers each | 1,787 | 1,078 |
| `KDTree`, 300,000 points in 3 dimensions | 78 | 90 |
| `query`, the 8 nearest of 300,000 | 475 | 939 |
| `query_pairs`, 300,000 points | 130 | 85 |
| `sparse_distance_matrix`, 300,000 points | 344 | 165 |
| `ConvexHull`, 30,000 points on a sphere | 56 | 58 |
| `Delaunay`, 30,000 points in the plane | 62 | 63 |
| `Delaunay`, 30,000 points in space | 349 | 356 |
| `Voronoi`, 30,000 points in space | 498 | 642 |
| `Rotation.from_euler`, 100,000 | 7.8 | 57 |
| `Rotation.mul`, 100,000 | 1.1 | 32 |
| `Rotation.as_matrix`, 100,000 | 0.90 | 0.65 |

## What is not here

- `float32`, `longdouble`, object and masked arrays, array API backends, deprecated names (`tsearch` and the modules `ckdtree`, `kdtree`, `qhull` among them) and plotting.
- `workers` of the tree's queries and `out` of `pdist` and `cdist`.
- Qhull's options for scaling the input to a box (`Qbk:n`, `QBk:n`, `QbB`), for a random turn (`QR`), `Qa`, `Qg`, `QV`, `Q15`, `R`, and those that print or trace. They are refused with an error.
