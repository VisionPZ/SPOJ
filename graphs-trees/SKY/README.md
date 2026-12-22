# SKY — Sky Lift (SPOJ)

https://www.spoj.com/problems/SKY/

## Problem

An $N \times N$ grid holds skyscrapers whose heights follow a modular formula. Find the cheapest vertical trip between two skyscraper roofs. Sideways steps between neighbors are free when the target roof reaches the current floor. Moving one floor up or down costs 1.

Input has three lines:

- Line 1 holds one integer `N`, the grid side length.
- Line 2 holds four 1-based integers `xa`, `ya`, `xb`, `yb` for the start and target skyscrapers.
- Line 3 holds `A`, `B`, and `C` for $h_{ij}=(((i-1)N+j-1)A+B)\bmod C$.

Output one integer: the minimum total vertical cost.

This table lists the input limits and judge constraints.

| Item | Limit |
| :--- | :--- |
| Grid side `N` | $1 \le N \le 1000$ |
| Coordinates `xa, ya, xb, yb` | $1 \le x, y \le N$ |
| Formula values `A, B, C` | $1 \le A, B, C \le 10^9$ |
| Time limit | 1145 ms |
| Memory limit | 1536 MB |
| Source cap | 50000 bytes |

A grid has at most one million cells, and heights lie between $0$ and $C - 1$.

Sample input:

```text
3
1 1 3 3
5 5 7
```

Sample output:

```text
2
```

## Idea

Lower the floor only once, like draining water until a bridge of tall rooftops connects start and finish. Moving higher shrinks the reachable set of buildings. So the cheapest trip drops to one lowest floor `meetHeight`, walks sideways for free, and climbs to `targetHeight`.

We find `meetHeight` with a descending radix sort and a disjoint-set union (DSU, a structure that merges connected groups in near-constant time). Each cell is processed at most once, so the work stays linear in the grid size instead of running repeated graph searches. This idea cuts out up to 30 full-grid searches and finds the exact bottleneck floor in one pass.

## Why It Works

1. Any valid path from `startHeight` to `targetHeight` hits some minimum floor $M$. Every building along that path has height at least $M$, so the path stays valid if the elevator walks the entire route at floor $M$.
2. Replacing up-and-down detours with a drop to $M$ and a climb from $M$ keeps the path valid and cannot increase cost. By the triangle inequality, total vertical distance is at least `(startHeight - M) + (targetHeight - M)`.
3. No floor can exceed `minEndpointHeight = min(startHeight, targetHeight)` because both endpoint roofs bound the path.
4. Adding cells with height at least `minEndpointHeight` first catches every free-bridge case during a single scan.
5. Remaining cells are added from tallest to shortest. The first height that joins `startIndex` and `targetIndex` in the DSU is the largest valid floor `meetHeight`.
6. Padding the grid with a one-cell border of zeros keeps every interior cell off the edges and removes bounds checks inside neighbor loops.

This table explains every term in the final cost formula.

| Term | Role |
| :--- | :--- |
| `startHeight` | Height of the starting skyscraper `(startRow, startCol)` |
| `targetHeight` | Height of the target skyscraper `(targetRow, targetCol)` |
| `meetHeight` | Highest minimum-floor level joining start and target |
| `totalCost` | `(startHeight - meetHeight) + (targetHeight - meetHeight)` |

All terms stay non-negative and fit safely in a signed 64-bit integer.

For the sample (`N = 3`, `(1, 1)` to `(3, 3)`, `A = 5`, `B = 5`, `C = 7`), the formula builds this grid.

| Row | Col 1 | Col 2 | Col 3 |
| :--- | ---: | ---: | ---: |
| 1 | 5 | 3 | 1 |
| 2 | 6 | 4 | 2 |
| 3 | 0 | 5 | 3 |

The endpoint heights are `startHeight = 5` and `targetHeight = 3`, so `minEndpointHeight = 3`. All cells with height at least 3 already connect `(1, 1)` to `(3, 3)` through `(2, 1)`, `(2, 2)`, and `(3, 2)`. Thus `meetHeight = 3`, and `totalCost = (5 - 3) + (3 - 3) = 2`.

## Code

Disjoint-set union helpers track active skyscraper components with negative sizes stored at each root.

```nim
proc findRoot(parent: var seq[int32], nodeIndex: int32): int32 =
  var current = nodeIndex
  while parent[current] > 0'i32:
    let grand = parent[parent[current]]
    if grand > 0'i32:
      parent[current] = grand
      current = grand
    else:
      return parent[current]
  return current

proc uniteCells(parent: var seq[int32], firstIndex: int32, secondIndex: int32) =
  var firstRoot = findRoot(parent, firstIndex)
  var secondRoot = findRoot(parent, secondIndex)
  if firstRoot == secondRoot:
    return
  if parent[firstRoot] > parent[secondRoot]:
    swap(firstRoot, secondRoot)
  parent[firstRoot] = parent[firstRoot] + parent[secondRoot]
  parent[secondRoot] = firstRoot
```

Zero marks an inactive cell, and negative values hold component size at each root. Because `cellIndex` is at least `paddedStride + 1`, zero never collides with a valid interior cell. Path halving keeps each lookup near $O(1)$.

Input parsing reads all text once, computes endpoint heights directly, and scans the grid to activate tall cells.

```nim
  let stepA = multiplierA mod modulusC
  var currentHeight = offsetB mod modulusC

  for row in 1 .. gridSize:
    let rowOffset = int32(row) * paddedStride
    for col in 1 .. gridSize:
      let cellIndex = rowOffset + int32(col)
      if currentHeight >= minEndpointHeight:
        parent[cellIndex] = -1'i32
        let upIndex = cellIndex - paddedStride
        if parent[upIndex] != 0'i32:
          uniteCells(parent, cellIndex, upIndex)
        let leftIndex = cellIndex - 1'i32
        if parent[leftIndex] != 0'i32:
          uniteCells(parent, cellIndex, leftIndex)
      else:
        packedCells[lowCount] = (currentHeight shl indexBits) or int64(cellIndex)
        lowCount = lowCount + 1
        if currentHeight > maxLowHeight:
          maxLowHeight = currentHeight
      currentHeight = currentHeight + stepA
      if currentHeight >= modulusC:
        currentHeight = currentHeight - modulusC
```

Updating `currentHeight` by addition and one conditional subtraction avoids a division inside the million-cell loop. Cells below `minEndpointHeight` pack height and index into one 64-bit integer for fast sequential sorting. Up and left checks suffice because later cells have not appeared yet.

Three 10-bit radix passes sort low cells in ascending order of height when endpoints are not yet connected.

```nim
      var shiftBits = 0
      while shiftBits < 30:
        if (maxLowHeight shr shiftBits) == 0'i64:
          break
        for i in 0 ..< radixSize:
          bucketCounts[i] = 0'i32
        let totalShift = shiftBits + indexBits
        for i in 0 ..< lowCount:
          let bucket = int((packedCells[i] shr totalShift) and radixMask)
          bucketCounts[bucket] = bucketCounts[bucket] + 1'i32
        var prefixOffset = 0'i32
        for i in 0 ..< radixSize:
          let countHere = bucketCounts[i]
          bucketCounts[i] = prefixOffset
          prefixOffset = prefixOffset + countHere
        for i in 0 ..< lowCount:
          let packedItem = packedCells[i]
          let bucket = int((packedItem shr totalShift) and radixMask)
          let destPos = bucketCounts[bucket]
          scratchCells[destPos] = packedItem
          bucketCounts[bucket] = destPos + 1'i32
        swap(packedCells, scratchCells)
        shiftBits = shiftBits + radixBits
```

Because every height is below $10^9 < 2^{30}$, at most three passes run. Checking `maxLowHeight shr shiftBits` skips unneeded upper passes when heights are small. Each pass touches memory linearly across `radixSize = 1024` buckets.

Scanning sorted low cells from tallest to shortest finds the exact bottleneck height `meetHeight`.

```nim
    meetHeight = 0'i64
    for i in countdown(lowCount - 1, 0):
      let packedItem = packedCells[i]
      let cellIndex = int32(packedItem and indexMask)
      parent[cellIndex] = -1'i32
      let upIndex = cellIndex - paddedStride
      if parent[upIndex] != 0'i32:
        uniteCells(parent, cellIndex, upIndex)
      let downIndex = cellIndex + paddedStride
      if parent[downIndex] != 0'i32:
        uniteCells(parent, cellIndex, downIndex)
      let leftIndex = cellIndex - 1'i32
      if parent[leftIndex] != 0'i32:
        uniteCells(parent, cellIndex, leftIndex)
      let rightIndex = cellIndex + 1'i32
      if parent[rightIndex] != 0'i32:
        uniteCells(parent, cellIndex, rightIndex)
      if findRoot(parent, startIndex) == findRoot(parent, targetIndex):
        meetHeight = packedItem shr indexBits
        break
```

Every cell joins all active orthogonal neighbors without boundary checks thanks to the zero border. The loop halts on the first cell that merges `startIndex` and `targetIndex`. That cell's height is the maximum feasible floor `meetHeight`.

## Complexity

Let $V = N^2$ be the number of skyscrapers and $K = \lceil \log_{1024} C \rceil \le 3$ be the radix pass count.

This table breaks down time and space across all phases.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan and endpoint formula | $O(1)$ | $O(1)$ |
| Initial grid scan and tall-cell DSU | $O(V \cdot \alpha(V))$ | $O(V)$ |
| 10-bit LSD radix sort of low cells | $O(K \cdot V)$ | $O(V)$ |
| Descending low-cell DSU activation | $O(V \cdot \alpha(V))$ | $O(V)$ |
| Total | $O(V \cdot (K + \alpha(V)))$ | $O(V)$ |

Peak memory stays around 20 MB for $N = 1000$, using one `int32` parent array and two `int64` sort buffers. By contrast, binary searching the floor value with a breadth-first search takes $O(V \log C)$ time, roughly ten times more cell visits on large `C`. Packing height with cell index and sorting in three radix passes keeps the solution fast and well within limits.
