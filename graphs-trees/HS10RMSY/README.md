# HS10RMSY — Check Ramsey (SPOJ)

<https://www.spoj.com/problems/HS10RMSY/>

## Problem

Each test gives a two-colored complete graph on `n` vertices (`3 <= k <= l <= n < 100`, `k, l <= 10`).
Input lists the `e` red edges as pairs `(x, y)` with `0 <= x, y < n`.
Every other pair of distinct vertices forms a blue edge.

For each of `T <= 100` tests, count two values.
First, count complete subgraphs of size `k` with all blue edges.
Second, count complete subgraphs of size `l` with all red edges.

Print each result in the exact two-line format required by the statement.
Case numbers start at `1`, and blank lines separate input cases.
Each graph has edge probability close to `1/2`, so red and blue graphs both stay near half density.

## Idea

Because `n < 100`, each vertex adjacency row fits inside two 64-bit unsigned integers (`lo` and `hi`).
Bitwise `and` computes common neighbors of a partial clique in two instructions.
Hardware population count (`__builtin_popcountll`) and trailing-zero scan (`__builtin_ctzll`) walk candidates quickly.

First, build the red adjacency matrix from the input while ignoring self-loops and duplicate pairs.
Then define the blue adjacency matrix as the complement of the red matrix on all `n` vertices.
Solve both colors with the same clique-counting routine `solveGraph`.

Inside `solveGraph`, compute a degeneracy ordering of vertices by repeatedly picking the remaining vertex of minimum degree.
If the largest forward degree plus one is smaller than `target`, no clique of size `target` exists.
If the total edge count is below `target * (target - 1) / 2`, return zero immediately.

The table below summarizes how the solver dispatches each graph shape.

| Graph shape | Strategy | Why it stays fast |
| :--- | :--- | :--- |
| Disconnected complement | Multiply component clique polynomials | Factors joins such as complete graphs and split graphs |
| Disconnected graph | Sum component clique polynomials | Splits unions such as disjoint cliques |
| Max degree at most `2` | Direct vertex, edge, and triangle formula | Connected subgraphs are paths or cycles |
| Max non-degree at most `2` | Path and cycle independent-set DP | Handles complements of paths and cycles linearly |
| Sparse complement (`nonEdges <= 3n`) | Branch on max non-degree vertex | Removes many non-neighbors per recursive call |
| General graph | Degeneracy-ordered forward bitset search | Prunes branches when too few candidates remain |

This split keeps both typical random graphs and structured dense extremes fast.

## Why It Works

Every clique of size `s` in a graph `G` has a unique first vertex `v` in any fixed vertex order.
The remaining `s - 1` vertices must lie in the common forward neighborhood of `v` and all earlier chosen vertices.
Because `countCliquesForward` clears each vertex from the remaining mask as it scans forward, it counts each clique once.

At `need == 2`, the function counts edges directly inside the candidate set using `countEdgesIn`.
For larger `need`, it checks two exact bounds before recursing.
The outer loop stops when fewer than `need` vertices remain, and each step skips branches with fewer than `need - 1` common neighbors.

```nim
  while remLo != 0'u64 and remaining >= need:
    let bit = remLo and (0'u64 - remLo)
    let vertex = int(ctz64(remLo))
    remLo = remLo xor bit
    dec remaining
    let nextLo = adjLo[vertex] and remLo
    let nextHi = adjHi[vertex] and remHi
    let nextSize = countBits(nextLo, nextHi)
    if nextSize >= need - 1:
      total += countCliquesForward(nextLo, nextHi, nextSize, need - 1)
```

For structured graphs, the clique polynomial preserves exact counts under two graph operations.
A clique in a graph join picks any subset of size `i` from one side and `s - i` from the other side.
Therefore, connected components of the complement multiply their clique polynomials modulo `x^(target + 1)`.

A clique in a disjoint union of graphs lies entirely inside one component.
Therefore, connected components of the graph add their clique polynomials for every degree `s >= 1`.
Both operations preserve exact `int64` counts because the maximum answer is `C(99, 10) = 15,579,278,510,796`, well below `2^63 - 1`.

## Code

The solver stores each adjacency row in a pair of `uint64` arrays and relabels vertices into degeneracy order.
Here is the `solveGraph` entry point that applies the early bounds and picks the fast path.

```nim
proc solveGraph(srcLo, srcHi: var array[maxVertices, uint64], vertexCount, target: int): int64 =
  if target > vertexCount:
    return 0'i64
  let maxForwardDeg = buildDegeneracyOrder(srcLo, srcHi, vertexCount)
  if maxForwardDeg + 1 < target:
    return 0'i64
  var allLo = 0'u64
  var allHi = 0'u64
  for idx in 0..<vertexCount:
    setBit(allLo, allHi, idx)
  let edgeCount = countEdgesIn(allLo, allHi)
  let needEdges = int64(target * (target - 1) div 2)
  if edgeCount < needEdges:
    return 0'i64
  let maxEdges = int64(vertexCount * (vertexCount - 1) div 2)
  let nonEdgeCount = maxEdges - edgeCount
  var compLo = 0'u64
  var compHi = 0'u64
  firstComponent(allLo, allHi, true, compLo, compHi)
  let compDisconnected = (compLo != allLo or compHi != allHi)
  if not compDisconnected:
    firstComponent(allLo, allHi, false, compLo, compHi)
  let graphDisconnected = (not compDisconnected) and (compLo != allLo or compHi != allHi)
  if compDisconnected or graphDisconnected or nonEdgeCount <= 3'i64 * int64(vertexCount):
    let poly = cliquePoly(allLo, allHi, target)
    return poly[target]
  result = countCliquesForward(allLo, allHi, vertexCount, target)
```

For complement components that form a path or cycle, `pathIndepPoly` computes the independent-set polynomial directly.
Taking a vertex skips its predecessor, and skipping a vertex allows either choice before it.

```nim
proc pathIndepPoly(length, maxK: int): array[11, int64] =
  var skipPrev: array[11, int64]
  var takePrev: array[11, int64]
  skipPrev[0] = 1'i64
  if length >= 1 and maxK >= 1:
    takePrev[1] = 1'i64
  for step in 2..length:
    var skipCurr: array[11, int64]
    var takeCurr: array[11, int64]
    for size in 0..maxK:
      skipCurr[size] = skipPrev[size] + takePrev[size]
    for size in 1..maxK:
      takeCurr[size] = skipPrev[size - 1]
    skipPrev = skipCurr
    takePrev = takeCurr
  for size in 0..maxK:
    result[size] = skipPrev[size] + takePrev[size]
```

## Complexity

Building the adjacency matrix takes `O(n + e)` time per test case.
Computing the degeneracy order and relabeling takes `O(n^2)` bitset operations, with each row occupying two 64-bit words.
Finding connected components in either the graph or its complement also takes `O(n^2)` time.

On a general graph, forward recursion visits at most one node per clique of size up to `target - 2`.
In a random half-density graph on `99` vertices with `target <= 10`, the candidate set shrinks by half per level.
Thus, the expected search tree stays bounded by a few hundred thousand nodes per graph.

For structured complement components, path and cycle DP runs in `O(n * target)` time.
Multiplying two truncated polynomials of degree `target` takes `O(target^2)` time.
Memory stays `O(n)` words for adjacency matrices plus `O(1)` stack arrays for recursion and binomial coefficients.
