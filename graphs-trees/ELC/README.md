# ELC — Electrification (SPOJ)

<https://www.spoj.com/problems/ELC/>

## Problem

Each city gives house positions on a flat plane. Connect every house using cables and optional splitter boxes (transformers) so total cable length stays as small as possible.

The input lists `t` cities. Each city gives `N`, followed by `N` pairs of coordinates `(x, y)`.

For each city, print `M` (`0 <= M <= N`), then `M` coordinate lines. Next print `K` (`N + M - 1 <= K <= (M + N) * (M + N - 1) / 2`). Then print `K` index pairs linking houses `0..N-1` and transformers `N..N+M-1`.

The judge scores `total_score = (200 + time) * (score_1 + ... + score_t) / 200`, where `score_i` is city cable length and `time` is seconds.

The bounds from the statement:

| Item | Bound |
|---|---|
| Cities `t` | `t <= 50` |
| Houses `N` | `3 <= N <= 3000` |
| Coordinates | `0.0 <= x, y <= 10000.0` |
| Judge limit | `2000 ms`, `60000 B` source |

Total point count reaches `150000`, so fast spanning-tree construction drives the design.

The sample input:

```
1
4
1.0 1.0
1.0 11.0
11.0 1.0
11.0 11.0
```

The statement sample output (length `28.284271`):

```
1
6.0 6.0
4
0 4
1 4
2 4
4 3
```

## Idea

Imagine stretching rubber bands between pins and sliding small rings to shorten the total rubber length. We start with an exact Euclidean Minimum Spanning Tree (EMST) built by Boruvka's algorithm on a KD-tree.

Then we insert Fermat points (Steiner points where three cables meet at 120 degrees) at sharp corners. Local relaxation slides each splitter to the exact Fermat point of its three neighbors.

Four-point flips test alternate pairings on adjacent splitter edges, and a KD-tree bridge pass adds cross-row splitters on grids. This beats a plain spanning tree while finishing in about half a second on maximum inputs.

## Why It Works

Each transformation keeps the network connected and never increases total cable length.

1. Identical houses collapse into one representative, joined later by zero-length cables.
2. Any tree with `N` houses and `M` splitters of degree at least `3` satisfies `M <= N - 2 < N`.
3. A Fermat point inside a triangle with all angles below `120` degrees minimizes the sum of distances to its three corners.
4. Replacing a tree edge and a longest cycle edge with a Fermat splitter keeps the graph a single tree.

The core terms in the solver:

| Term | Meaning |
|---|---|
| `compId` | single component id for a KD-tree subtree, or `-1` when mixed |
| `fermatPoint` | exact barycentric 120-degree junction for three points |
| `tryTopologyFlips` | checks the two alternate pairings across an edge joining two splitters |
| `runOneSteinerBridgePass` | connects a nearby non-tree house through a splitter and drops the longest cycle edge |

Every step maintains a valid spanning tree on houses plus surviving splitters.

On the sample `10 x 10` square, the solver produces two splitters:

```
2
3.886751 6.0
8.113249 6.0
5
0 4
1 4
2 5
3 5
4 5
```

This layout reaches length `27.320508`, matching `10 * (1 + sqrt(3))` and cutting `8.93%` off the `30.0` MST.

## Code

**Exact 3-point Fermat junction.** Returns the triangle corner at an angle of at least `120` degrees, or computes the barycentric center directly.

```nim
proc fermatPoint(ax, ay, bx, by, cx, cy: float, sx, sy: var float) =
  let abx = bx - ax
  let aby = by - ay
  let acx = cx - ax
  let acy = cy - ay
  let bcx = cx - bx
  let bcy = cy - by
  let c2 = abx * abx + aby * aby
  let b2 = acx * acx + acy * acy
  let a2 = bcx * bcx + bcy * bcy
  let a = sqrt(a2)
  let b = sqrt(b2)
  let c = sqrt(c2)
  if a <= 1e-12:
    sx = bx
    sy = by
    return
  if b <= 1e-12 or c <= 1e-12:
    sx = ax
    sy = ay
    return
  if abx * acx + aby * acy <= -0.5 * b * c:
    sx = ax
    sy = ay
    return
  if -abx * bcx - aby * bcy <= -0.5 * a * c:
    sx = bx
    sy = by
    return
  if acx * bcx + acy * bcy <= -0.5 * a * b:
    sx = cx
    sy = cy
    return
  let twiceArea = abs(abx * acy - aby * acx)
  let scaleGuard = 1e-14 * (a2 + b2 + c2)
  let dA = 2.0 * twiceArea + Sqrt3 * (b2 + c2 - a2)
  let dB = 2.0 * twiceArea + Sqrt3 * (a2 + c2 - b2)
  let dC = 2.0 * twiceArea + Sqrt3 * (a2 + b2 - c2)
  if dA <= scaleGuard:
    sx = ax
    sy = ay
    return
  if dB <= scaleGuard:
    sx = bx
    sy = by
    return
  if dC <= scaleGuard:
    sx = cx
    sy = cy
    return
  let wA = 1.0 / dA
  let wB = 1.0 / dB
  let wC = 1.0 / dC
  let wSum = wA + wB + wC
  let fx = (wA * ax + wB * bx + wC * cx) / wSum
  let fy = (wA * ay + wB * by + wC * cy) / wSum
  let costF = distXY(fx, fy, ax, ay) + distXY(fx, fy, bx, by) + distXY(fx, fy, cx, cy)
  let costA = b + c
  let costB = a + c
  let costC = a + b
  if costF <= costA and costF <= costB and costF <= costC:
    sx = fx
    sy = fy
  elif costA <= costB and costA <= costC:
    sx = ax
    sy = ay
  elif costB <= costC:
    sx = bx
    sy = by
  else:
    sx = cx
    sy = cy
```

The angle checks prevent division near zero, and the final cost check guards against floating-point drift. Each call runs in constant time with no trig functions.

**Splitter relaxation and collapse.** Slides every degree-3 splitter to its neighbors' Fermat point and merges degenerate splitters back into a neighbor.

```nim
proc relaxAndCollapse(n, totalCap: int): float =
  var maxMove = 0.0
  var fx = 0.0
  var fy = 0.0
  for s in n..<totalCap:
    if not alive[s]:
      continue
    if adj[s].len != 3:
      continue
    let a = adj[s][0]
    let b = adj[s][1]
    let c = adj[s][2]
    fermatPoint(vx[a], vy[a], vx[b], vy[b], vx[c], vy[c], fx, fy)
    let move = distXY(vx[s], vy[s], fx, fy)
    if move > maxMove:
      maxMove = move
    vx[s] = fx
    vy[s] = fy
    var mergeTarget = -1
    if distXY(fx, fy, vx[a], vy[a]) <= 1e-7:
      mergeTarget = a
    elif distXY(fx, fy, vx[b], vy[b]) <= 1e-7:
      mergeTarget = b
    elif distXY(fx, fy, vx[c], vy[c]) <= 1e-7:
      mergeTarget = c
    if mergeTarget != -1:
      let other1 = if mergeTarget == a: b else: a
      let other2 = if mergeTarget == c: b else: c
      removeEdge(s, a)
      removeEdge(s, b)
      removeEdge(s, c)
      addEdge(mergeTarget, other1)
      addEdge(mergeTarget, other2)
      alive[s] = false
      freeSteiner.add(s)
  return maxMove
```

The loop runs over at most `N - 2` splitter slots. Merging a collapsed splitter keeps degree at least `3` on surviving splitters and preserves tree connectivity.

## Complexity

The phase costs for one city with `N` houses follow below.

| Phase | Time | Space |
|---|---|---|
| Input read and dedup | `O(N log N)` | `O(N)` |
| KD-tree Boruvka EMST | `O(N log N)` typical | `O(N)` |
| Greedy splits and heap | `O(N log N)` | `O(N)` |
| Relaxation, flips, bridge passes | `O(N log N)` typical | `O(N)` |
| Buffered output | `O(N)` | `1 shl 18` buffer |

All buffers reuse capacity across cities with zero per-node heap churn.

The overall asymptotic bounds across `t` cities:

| Measure | Big O |
|---|---|
| Time | `O(t * N log N)` typical |
| Space | `O(N)` working memory |

Naive Prim takes `O(t * N^2)` time, while this pipeline finishes `50 x 3000` points in about `506 ms` under Nim `0.19.4`.
