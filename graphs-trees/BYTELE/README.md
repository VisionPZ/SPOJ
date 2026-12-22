# BYTELE — Bytelandian Telecom (SPOJ)

https://www.spoj.com/problems/BYTELE/

## Problem

Place each node of an undirected graph on a distinct integer grid point in `[0, 100] x [0, 100]`. Every edge must have a Manhattan distance from the given stock list while keeping the total cable length small.

Each test case gives `k` allowed cable lengths `p_1, ..., p_k`, node count `n`, edge count `m`, and `m` node pairs `(a_j, b_j)`. Output `city i Y` followed by `n` lines of `x y` coordinates, or `city i N` to skip a case.

The score for a solved case is `(m / sum) * ((p_1 + ... + p_k) / k)`, where `sum` is the total Manhattan length of all edges. The table below summarizes the problem bounds.

| Field | Limit |
| :--- | :--- |
| Test cases (`t`) | `1 <= t <= 1000` |
| Allowed lengths (`k`, `p_j`) | `1 <= k <= 100`, `1 <= p_j <= 100` |
| Graph size (`n`, `m`) | `1 <= n <= 100`, `1 <= m <= 1000` |
| Coordinates (`x`, `y`) | `0 <= x, y <= 100`, distinct per case |
| Time / Memory / Source | `2.954 s` / `1536 MB` / `50000 B` |

A small valid input fits in 100 by 100 coordinates and scores each solved city separately.

Sample input:

```
4
2 1 2
4 5
1 2
2 3
3 4
1 4
2 4
1 2
4 5
1 2
2 3
3 4
1 4
2 4
2 1 2
5 8
1 2
1 3
1 4
1 5
2 4
2 5
3 4
3 5
1 1
2 1
1 2
```

Sample output:

```
city 1 Y
0 0
0 1
1 1
1 0
city 2 Y
2 0
1 1
0 2
0 0
city 3 Y
0 1
0 2
1 1
1 2
0 0
city 4 N
```

## Idea

Think of pinning buttons onto graph paper so each string pulls to an exact allowed length and stays as short as possible.

The solver handles each connected component separately. It places nodes near the median of placed neighbors, then repairs bad edges with diamond moves and simulated annealing.

Simulated annealing accepts occasional worse moves to escape local traps. Once all edges are valid, swaps, median jumps, and greedy tightening lower total cable length inside a fixed work budget.

Trying all grid assignments fails because `10201^100` states exist, while guided diamond moves snap invalid edges straight onto legal distances.

## Why It Works

1. Multi-edges share one weighted adjacency entry. Merging duplicates preserves both feasibility and the exact total length while cutting inner-loop work.
2. Manhattan distance obeys parity: `|x1 - x2| + |y1 - y2|` has the same parity as `(x1 + y1) - (x2 + y2)`. When all allowed lengths are odd, a non-bipartite component cannot exist; when all are even or all are odd, diagonal and step-2 moves preserve parity.
3. Rotating coordinates (`U = x + y`, `V = x - y`) turns a Manhattan diamond into an axis-aligned square border. Two diamonds intersect on a few border crossings in constant time.
4. When only one allowed length exists (`k = 1`), any valid placement has total length `m * p_1` and stops immediately.
5. Isolated nodes have zero edges and take the first open cells at the end. Components pack onto separate anchors using one shared occupancy grid so no two nodes overlap.
6. The program uses a fixed edge-work budget and a seeded `xorshift64*` generator, so repeated runs always return identical bytes.

The table below maps each formula term to its meaning.

| Term | Meaning |
| :--- | :--- |
| `d(a, b)` | `|x_a - x_b| + |y_a - y_b|`, shortest street path between nodes |
| `U, V` | `x + y` and `x - y`, rotated coordinates turning diamonds into squares |
| `nearestGap[d]` | Minimum `|d - p|` across allowed lengths `p` |
| `edgeScore` | `m * d` when legal, or a large violation penalty plus `nearestGap[d]` |
| `cityScore` | `(m / sum) * ((p_1 + ... + p_k) / k)` |

Each term keeps feasibility ahead of length while steering invalid edges toward the closest legal ring.

Worked example from sample city 1 (`P = {1, 2}`, `n = 4`, `m = 5`):

| Edge | Node A | Node B | Distance | Allowed |
| :--- | :--- | :--- | :--- | :--- |
| `(1, 2)` | `(0, 0)` | `(0, 1)` | `1` | yes |
| `(2, 3)` | `(0, 1)` | `(1, 1)` | `1` | yes |
| `(3, 4)` | `(1, 1)` | `(1, 0)` | `1` | yes |
| `(1, 4)` | `(0, 0)` | `(1, 0)` | `1` | yes |
| `(2, 4)` | `(0, 1)` | `(1, 0)` | `2` | yes |

All 5 edges are legal with `sum = 6`, giving `(5 / 6) * (3 / 2) = 1.25`.

Worked example from sample city 2 (`P = {2}`, `n = 4`, `m = 5`):

| Node | `(x, y)` | `(U, V)` | Parity `(x + y) mod 2` |
| :--- | :--- | :--- | :--- |
| `1` | `(2, 0)` | `(2, 2)` | `0` |
| `2` | `(1, 1)` | `(2, 0)` | `0` |
| `3` | `(0, 2)` | `(2, -2)` | `0` |
| `4` | `(0, 0)` | `(0, 0)` | `0` |

Every node shares even parity and every edge has distance `2`, giving `sum = 10` and score `(5 / 10) * 2 = 1.0`.

## Code

Bulk input scanner and buffered output writer:

```nim
proc readAllInput() =
  var chunk: array[65536, char]
  while true:
    let got = readBuffer(stdin, addr chunk[0], chunk.len)
    if got <= 0:
      break
    let oldLen = inputData.len
    inputData.setLen(oldLen + got)
    copyMem(addr inputData[oldLen], addr chunk[0], got)

proc nextInt(): int =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  value

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc maybeFlush() =
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()
```

This reader loads stdin in `65536`-byte chunks into `inputData`, parses integers by index without splitting, and flushes `outputBuffer` every `262144` bytes. It avoids per-line copies, token allocations, and per-line stream flushes. Its cost is linear in the input and output byte lengths.

Constant-time diamond point sampler:

```nim
proc pickDiamondPoint(centerX, centerY, radius: int, outX, outY: var int) {.inline.} =
  let seg = randInt(4)
  let step = randInt(radius)
  if seg == 0:
    outX = centerX + radius - step
    outY = centerY + step
  elif seg == 1:
    outX = centerX - step
    outY = centerY + radius - step
  elif seg == 2:
    outX = centerX - radius + step
    outY = centerY - step
  else:
    outX = centerX + step
    outY = centerY - radius + step
```

The four branches walk the four sides of a Manhattan diamond of radius `radius`, covering all `4 * radius` points uniformly. It avoids rejecting off-distance random points. Its cost is `O(1)`.

Parity bipartiteness check for odd-only length sets:

```nim
proc checkParityBipartite(startNode: int): bool =
  var head = 0
  var tail = 0
  for i in 0 ..< compSize:
    nodeColor[compNodes[i]] = -1
  nodeColor[startNode] = 0
  compQueue[tail] = startNode
  inc tail
  while head < tail:
    let cur = compQueue[head]
    inc head
    let nextColor = 1 - nodeColor[cur]
    for k in 0 ..< adjDeg[cur]:
      let nbr = adjNode[cur][k]
      if nodeColor[nbr] == -1:
        nodeColor[nbr] = nextColor
        compQueue[tail] = nbr
        inc tail
      elif nodeColor[nbr] != nextColor:
        return false
  true
```

Breadth-first 2-coloring checks whether an odd-only component can ever fit the grid checkerboard. It avoids wasting search iterations on impossible odd cycles. Its cost is `O(c + e_c)` for a component with `c` nodes and `e_c` edges.

Rotated-coordinate diamond intersection:

```nim
  let firstU = firstX + firstY
  let firstV = firstX - firstY
  let secondU = secondX + secondY
  let secondV = secondX - secondY
  let loU1 = firstU - firstR
  let hiU1 = firstU + firstR
  let loV1 = firstV - firstR
  let hiV1 = firstV + firstR
  let loU2 = secondU - secondR
  let hiU2 = secondU + secondR
  let loV2 = secondV - secondR
  let hiV2 = secondV + secondR
```

Converting to `(U, V)` turns both diamonds into axis-aligned square borders. Checking corner crossings and collinear overlaps avoids scanning all `4 * r` border points when `r` is large. Its cost is `O(1)` per pair of radii.

Greedy coordinate tightening around neighbor medians:

```nim
      for dx in -boxRadius .. boxRadius:
        let px = medX + dx
        if px < 0 or px >= gridSide:
          continue
        for dy in -boxRadius .. boxRadius:
          let py = medY + dy
          if py < 0 or py >= gridSide:
            continue
          if gridOwner[cellIndex(px, py)] != -1:
            continue
          var candLen = 0
          if vertexPlacedLenFeasible(nodeIdx, px, py, candLen) and candLen < bestCandLen:
            bestCandLen = candLen
            bestCandX = px
            bestCandY = py
```

This scan checks open cells near the median `(medX, medY)` and moves `nodeIdx` only when all edges remain legal and total length drops. It avoids breaking feasibility while compressing clusters. Each vertex check costs `O(boxRadius^2 * deg)`.

## Complexity

The table below gives time and space per phase. Let `B` be the edge work budget, `t` the case count, and `G = 101` the grid side.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan and output buffer | `O(input + output)` | `O(input + flushBlock)` |
| Allowed-length table and nearest gaps | `O(t * (k log k + G * k))` | `O(G)` |
| Graph construction and component split | `O(sum(n + m))` | `O(n^2)` |
| Greedy placement, repair, and tightening | `O(B)` bounded edge checks | `O(G^2 + n)` |
| Total | `O(input + output + t * G * k + B)` | `O(input + G^2 + n^2)` |

A brute-force search tries up to `G^(2n)` placements per case. This solver runs linearly in `B` and stores the grid in one static `10 KB` array.
