# AOC2512 — AoC - Christmas Tree Farm - Part 3 (SPOJ)

<https://www.spoj.com/problems/AOC2512/>

## Problem

Pack a given multiset of 3x3 polyomino shapes onto an infinite grid without overlap. Rotate or reflect each shape freely to shrink the bounding rectangle around all filled `#` cells.

The input first defines shapes `0..K`, each as a header `k:` followed by three rows of `#` and `.`. Then each challenge line gives `NxM: a_0 a_1 ... a_K`, where `N` and `M` are ignored.

For every shape copy, output `BOX_ID TRANSFORMATION_ID X Y` using transform IDs `0..7` and top-left coordinates `(X, Y)`. Print an empty line after each challenge, matching the reference output format.

Each challenge scores `100 * covered_area / (width * height)`, and the total score sums all challenges.

The table below lists the main bounds for this problem:

| Item | Bound |
|---|---|
| Shape box size | `3 x 3` cells (`0..9` filled cells) |
| Transforms | `8` dihedral symmetries (`0..7`) |
| Grid | Unlimited integer plane |
| Source limit | `50000 B` |
| Time limit | `1s-8s` |

Smaller bounding boxes yield higher density scores on every challenge.

The statement sample input:

```
0:
###
.#.
##.

1:
.#.
###
##.

10x10: 2 1
3x3: 0 2
```

Our solver output for the sample (scores `18/21` and `12/18`, with a trailing blank line):

```
0 0 2 0
0 4 4 0
1 0 0 0

1 0 0 3
1 0 0 0

```

## Idea

Fill the first open grid cell from top to bottom and left to right, like laying tiles in a tight row. Each shape orientation has one top-leftmost `#` cell, so it has one candidate placement per open cell.

This avoids scanning the whole grid for every shape and drops per-placement work to a few bit checks. We also test exact searches for `1..3` shapes, periodic lattice tilings for repeated shapes, and border peeling.

Combining fast hole-filling with periodic tilings keeps density high while finishing large inputs well within one second.

## Why It Works

Every orientation is trimmed to its active `#` bounding box before packing, with identical 3x3 masks deduplicated. Shifting every final placement by `(-minX, -minY)` keeps all printed coordinates non-negative without changing bounding area.

In the first-empty-cell sweep, every cell before `(x0, y0)` in row-major order is already occupied or skipped. No valid placement covering `(x0, y0)` can place a `#` before it, so anchoring on `firstCol` is exact.

If no remaining shape fits `(x0, y0)`, marking it skipped prevents revisiting dead cells while preserving non-overlap. Real placements only occupy empty cells where bitwise `and` returns zero.

For repeated shapes, `computeLatticePlan` searches single-shape and pair-shape periodic lattices with zero overlap across nearby offsets. Skewed lattices shift row starts with `cStart` so tiles stay inside an axis-aligned rectangle.

For small challenges (`S = 1, 2, 3`), exact enumeration finds tight bounding boxes directly. Border peeling then attempts to remove pieces touching `maxX` or `maxY` and re-insert them inside the shrunk box.

All strategy budgets scale deterministically from `(totalShapes, activeOrients)`, so repeated runs produce identical output bytes.

## Code

Mapping each cell through the eight dihedral transforms `0..7`:

```nim
proc transformCell(base: array[3, array[3, bool]], transId: int, row: int, col: int): bool {.inline.} =
  case transId
  of 0: return base[row][col]
  of 1: return base[row][2 - col]
  of 2: return base[2 - row][col]
  of 3: return base[2 - col][row]
  of 4: return base[2 - row][2 - col]
  of 5: return base[col][2 - row]
  of 6: return base[col][row]
  else: return base[2 - col][2 - row]
```

- IDs `0..7` match identity, horizontal flip, vertical flip, rotations, and both diagonal flips.
- `buildOrientation` computes each transformed mask and skips duplicate symmetries.
- Trimming empty top and left borders lets pieces sit flush against row `0` and column `0`.

Testing overlap on the 64-bit word-packed grid:

```nim
proc canPlace(grid: BitGrid, gx: int, gy: int, orient: Orientation): bool {.inline.} =
  if gx < 0 or gy < 0 or gx + orient.trimW > grid.width or gy + orient.trimH > grid.height:
    return false
  let wordIdx = gx shr 6
  let bitOff = gx and 63
  let wpr = grid.wordsPerRow
  if bitOff <= 61:
    for row in 0..<orient.trimH:
      let mask = uint64(orient.rowMask[row]) shl bitOff
      if (grid.cells[(gy + row) * wpr + wordIdx] and mask) != 0'u64:
        return false
  else:
    let shiftRight = 64 - bitOff
    for row in 0..<orient.trimH:
      let m = uint64(orient.rowMask[row])
      let baseIdx = (gy + row) * wpr + wordIdx
      if (grid.cells[baseIdx] and (m shl bitOff)) != 0'u64:
        return false
      if (m shr shiftRight) != 0'u64:
        if (grid.cells[baseIdx + 1] and (m shr shiftRight)) != 0'u64:
          return false
  return true
```

- Each row stores `ceil(width / 64)` `uint64` words with zero fixed width cap.
- The fast path handles shifts `0..61` in a single word test per shape row.
- The edge branch splits a 3-bit mask cleanly across two neighboring words.

Finding the next open cell and scoring anchored candidates in `tryFirstEmptyGreedy`:

```nim
      while curWord < wpr:
        let inv = not workGrid.cells[rowBase + curWord]
        if inv != 0'u64:
          let col = (curWord shl 6) + int(ctz64(inv))
          if col < targetW:
            x0 = col
            y0 = curY
            foundEmpty = true
            break
        inc curWord
      if foundEmpty:
        break
      inc curY
      curWord = 0
    if not foundEmpty:
      return false
    if bestAreaLimit < 1_000_000_000:
      if skippedCells > maxAllowedHoles:
        return false
      if realMaxX >= realMinX and realMaxY >= realMinY:
        let curW = realMaxX - realMinX + 1
        let curH = realMaxY - realMinY + 1
        if curW * curH >= bestAreaLimit:
          return false
    var bestScore = -1_000_000_000
    var bestShape = -1
    var bestOrient = -1
    var bestGx = 0
    var bestGy = 0
    for ai in 0..<activeList.len:
      let shIdx = activeList[ai]
      let remRatio = (remCounts[shIdx] shl 10) div initCounts[shIdx]
      let orients = shapes[shIdx].orients
      for oi in 0..<orients.len:
        let orient = orients[oi]
        let gx = x0 - orient.firstCol
        let gy = y0
        if canPlace(workGrid, gx, gy, orient):
          let sc = scoreCandidate(workGrid, gx, gy, orient, remRatio, mode, shIdx, prevShapeIdx)
          if sc > bestScore:
            bestScore = sc
            bestShape = shIdx
            bestOrient = oi
            bestGx = gx
            bestGy = gy
    if bestShape < 0:
      setCell(workGrid, x0, y0)
      inc skippedCells
      continue
    let chosen = shapes[bestShape].orients[bestOrient]
    placeOnGrid(workGrid, bestGx, bestGy, chosen)
    trialItems[placed] = Placement(
      shapeIdx: bestShape,
      transId: chosen.transId,
      posX: bestGx - chosen.minC,
      posY: bestGy - chosen.minR
    )
```

- `ctz64(not word)` jumps straight to the lowest empty bit in constant time.
- Early abort stops weak trial widths once current area or skipped holes exceed the best score.
- Each active shape tests one anchor per distinct orientation, then updates `posX` and `posY` back to 3x3 coordinates.

## Complexity

Let `S` be the shape count in a challenge, `K` the active shape types, and `O <= 8K` their distinct orientations. Let `A` be total `#` area and `W x H` the grid size for one trial.

The table below breaks down time and space by phase:

| Phase | Time | Space |
|---|---|---|
| Input parsing | `O(input_bytes)` | `O(input_bytes + K)` |
| Lattice precompute | `O(K * O^2)` (constant small bounds) | `O(K)` |
| Small exact (`S <= 3`) | `O(O^2)` to `O(O^3)` | `O(1)` |
| First-empty greedy (per trial) | `O(W * H / 64 + S * O)` | `O(W * H / 64 + S)` |
| Border peel (per pass) | `O(W * H * O)` on small grids | `O(W * H / 64 + S)` |
| Buffered output | `O(S)` | `O(1)` fixed buffer |

Trial counts stay bounded by a deterministic work cap, so both time and memory scale linearly with total output size.
