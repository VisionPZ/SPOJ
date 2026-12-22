# NPOWM — Garden (SPOJ)

https://www.spoj.com/problems/NPOWM/

## Problem

Given a grid of positive cell costs and `k` required cells, choose a side-connected subset covering every required cell.
Minimize the sum of costs across all chosen cells, then print that sum and the chosen grid shape.

Input gives `n`, `m`, and `k` on the first line, an `n` by `m` grid of costs next, and `k` coordinate pairs below.
Output prints the minimum cost on line one, followed by `n` lines of `X` for chosen cells and `.` for skipped cells.

This table lists the input bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Grid dimensions `n`, `m` | `1 <= n, m <= 100` |
| Total cells `n * m` | `n * m <= 200` |
| Required cells `k` | `1 <= k <= min(n * m, 7)` |
| Cell cost `a_ij` | `1 <= a_ij <= 1000` |
| Time limit | `1000 ms` |
| Source limit | `50000 B` |
| Memory limit | `1536 MB` |

Every required cell has unique coordinates, and any minimum-cost connected grid plan is valid.

Sample input:

```text
3 3 2
1 2 3
1 2 3
1 2 3
1 2
3 3
```

Sample output:

```text
9
.X.
.X.
.XX
```

## Idea

Grow a connected patch of cells around every subset of required cells, meeting at one shared hub cell.
With at most `7` required cells, only `127` non-empty subsets exist, so dynamic programming stores the cheapest patch for every subset and endpoint cell.
Merging two disjoint patches at a hub costs `O(n * m)` per split, while Dijkstra extends each subset to neighboring cells using positive costs.

Naive subset search tries up to `2^200` grids, which never finishes.
Storing one cost per subset and hub cell shrinks the search to a tiny table and guarantees the global minimum.

## Why It Works

1. Any minimum-cost connected subset containing required subset `mask` and cell `cell` forms a tree after removing extra edges.
2. When `mask` holds one required cell, the cheapest tree ending at `cell` is the shortest node-weighted path from that cell.
3. When `mask` holds two or more required cells, either `cell` splits the tree into two disjoint subsets or `cell` sits at degree one.
4. At a split hub `cell`, combining `dp[sub][cell]` and `dp[other][cell]` counts `cellWeight[cell]` twice, so subtracting it once yields the exact union cost.
5. At a degree-one cell, the path from its nearest split hub or required cell adds positive cell costs, which Dijkstra relaxes in ascending distance order.
6. Every merge uses strictly smaller subsets, and every Dijkstra move increases distance strictly because all cell weights are at least `1`.
7. Those strict orders make the parent pointers acyclic, so iterative backtracking from `(fullMask, bestCell)` always terminates and marks one connected optimal subset.
8. Any overlap between merged subtrees can only reduce total weight, so the marked union matches `bestCost` exactly.

This table maps each table or array to its role.

| Symbol | Meaning |
| :--- | :--- |
| `dp[mask][cell]` | Minimum cost of a connected subset covering `mask` and `cell` |
| `parentKind[mask][cell]` | Origin tag: `kindBase`, `kindMove`, or `kindMerge` |
| `parentPrev[mask][cell]` | Previous cell for a move, or `sub` mask for a merge |
| `cellWeight[cell]` | Flower count paid when concrete covers `cell` |
| `chosen[cell]` | Final boolean mark printed as `X` or `.` |
| `heapKeys` | Min-heap storing `(curDist shl 8) or cell` |

Packing distance and cell index into one `int32` key avoids tuple overhead and breaks ties by smaller cell index.

Worked example for the `3` by `3` sample with required cells `(1, 2)` and `(3, 3)`:

- Cell `(1, 2)` has index `1` and cost `2`; cell `(3, 3)` has index `8` and cost `3`.
- Base states set `dp[1][1] = 2` and `dp[2][8] = 3`.
- Dijkstra for mask `1` reaches cell `(3, 2)` (index `7`) via `(2, 2)` at cost `2 + 2 + 2 = 6`.
- Dijkstra for mask `2` reaches cell `(3, 2)` directly at cost `3 + 2 = 5`.
- Merging masks `1` and `2` at `(3, 2)` yields `6 + 5 - 2 = 9`, which beats column `1` (`10`) and column `3` (`11`).
- Backtracking marks `(1, 2)`, `(2, 2)`, `(3, 2)`, and `(3, 3)` for a total cost of `9`.

## Code

Extend one subset mask to neighboring cells using a packed min-heap Dijkstra pass.

```nim
proc runDijkstra(mask: int, totalCells: int) =
  heapLen = 0
  for cell in 0..<totalCells:
    let curDist = dp[mask][cell]
    if curDist < infCost:
      heapPush((curDist shl 8) or int32(cell))
  while heapLen > 0:
    let key = heapPop()
    let curDist = key shr 8
    let cell = int(key and 255'i32)
    if curDist != dp[mask][cell]:
      continue
    let deg = int(adjCount[cell])
    for edgeIdx in 0..<deg:
      let nextCell = int(adjList[cell][edgeIdx])
      let nextDist = curDist + cellWeight[nextCell]
      if nextDist < dp[mask][nextCell]:
        dp[mask][nextCell] = nextDist
        parentKind[mask][nextCell] = kindMove
        parentPrev[mask][nextCell] = int16(cell)
        heapPush((nextDist shl 8) or int32(nextCell))
```

Because `totalCells` is at most `200`, shifting `curDist` left by `8` fits cleanly inside `int32`.
The guard `curDist != dp[mask][cell]` skips stale heap entries left behind by earlier relaxations.
Each accepted move records `kindMove` and the predecessor cell for backtracking.

Merge every unordered split of `mask` at each hub cell, then run Dijkstra for proper subsets.

```nim
  for mask in 1..fullMask:
    var sub = (mask - 1) and mask
    while sub > 0:
      let other = mask xor sub
      if sub < other:
        for cell in 0..<totalCells:
          let leftCost = dp[sub][cell]
          let rightCost = dp[other][cell]
          if leftCost < infCost and rightCost < infCost:
            let candCost = leftCost + rightCost - cellWeight[cell]
            if candCost < dp[mask][cell]:
              dp[mask][cell] = candCost
              parentKind[mask][cell] = kindMerge
              parentPrev[mask][cell] = int16(sub)
      sub = (sub - 1) and mask
    if mask < fullMask:
      runDijkstra(mask, totalCells)
```

Checking `sub < other` inspects each unordered disjoint pair `{sub, other}` once.
Subtracting `cellWeight[cell]` prevents charging the shared hub cell twice.
Skipping Dijkstra on `fullMask` is safe because adding positive cell weights cannot improve the overall minimum.

Trace parent pointers iteratively from `(fullMask, bestCell)` to mark all chosen cells.

```nim
  var stackTop = 0
  stackMask[stackTop] = int16(fullMask)
  stackCell[stackTop] = int16(bestCell)
  inc(stackTop)

  while stackTop > 0:
    dec(stackTop)
    let curMask = int(stackMask[stackTop])
    let curCell = int(stackCell[stackTop])
    chosen[curCell] = true
    let kind = parentKind[curMask][curCell]
    if kind == kindMove:
      stackMask[stackTop] = int16(curMask)
      stackCell[stackTop] = parentPrev[curMask][curCell]
      inc(stackTop)
    elif kind == kindMerge:
      let subMask = int(parentPrev[curMask][curCell])
      stackMask[stackTop] = int16(subMask)
      stackCell[stackTop] = int16(curCell)
      inc(stackTop)
      stackMask[stackTop] = int16(curMask xor subMask)
      stackCell[stackTop] = int16(curCell)
      inc(stackTop)
```

Popping before pushing keeps at most `k` frames live on the stack, well inside `stackCap`.
A `kindMove` step continues backward inside the same subset, while a `kindMerge` step splits into two disjoint subsets at `curCell`.

## Complexity

This table summarizes time and space cost for each phase and the full program.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input reading and graph setup | `O(N)` | `O(N)` |
| Subset merges across all masks | `O(3^k * N)` | `O(2^k * N)` |
| Dijkstra relaxation per mask | `O(2^k * N log N)` | `O(N)` |
| Reconstruction and buffered output | `O(k * N)` | `O(N)` |
| Total (`N = n * m <= 200`, `k <= 7`) | `O(3^k * N + 2^k * N log N)` | `O(2^k * N)` |

With `N <= 200` and `k <= 7`, the program visits fewer than `200000` merge states and stores under `200 KB` of DP tables.
Brute-force subset enumeration takes `O(2^N * N)`, which cannot handle even a `6` by `6` grid.
