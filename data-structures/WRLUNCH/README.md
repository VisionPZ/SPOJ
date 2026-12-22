# WRLUNCH — World Record Lunch (SPOJ)

https://www.spoj.com/problems/WRLUNCH/

## Problem

An S-shaped chain of tables alternates horizontal rows and vertical columns, with adjacent segments sharing one corner table. Each arriving group requests a contiguous block of empty tables inside a single row or column. Seat the group at the lowest starting index with empty neighbors on both ends, or else the lowest starting index that fits, or print `no`.

The first line holds five space-separated integers `NH`, `NV`, `H`, `V`, and `N`. The next `N` lines each hold one integer `Gi`, the table count needed by group `i`.

Print `N` lines, one per group. Each line prints the lowest valid starting table index, or `no` when no row or column holds `Gi` empty consecutive tables.

This table lists the stated constraints and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Rows (`NH`) | `1 <= NH <= 10,000` |
| Columns (`NV`) | `NH - 1 <= NV <= NH` |
| Tables per row (`H`) | `3 <= H <= 1,000` |
| Tables per column (`V`) | `3 <= V <= 1,000` |
| Groups (`N`) | `1 <= N <= 50,000` |
| Group size (`Gi`) | `1 <= Gi <= 1,000` |
| Time limit | `0.406 s - 1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50,000 B` |

The sample input and output follow verbatim.

```text
3 2 5 3 6
5
2
3
5
4
2
```

```text
1
7
11
no
14
9
```

## Idea

Think of the layout as a ledger with one line per row or column segment and two bookmarks showing the widest private gap and widest plain gap left in each. A max segment tree (a binary tree that tracks the largest number in each range) sits above those `NH + NV` segments and finds the leftmost segment that fits any group in `O(log(NH + NV))` steps.

Each segment tracks only its remaining empty runs as packed `(start, length)` pairs, created lazily when first touched. A naive scan across all `20,000,000` tables on every query runs orders of magnitude too slow for `50,000` groups.

Tracking segment capacities turns a `20,000,000`-table seating chart into a `20,000`-leaf tree.

## Why It Works

1. The S-shape is a single chain of `segmentCount = NH + NV` segments with lengths alternating `H, V, H, V, ...`. Adjacent segments share one corner table, and non-adjacent segments never touch because `H, V >= 3`.
2. Private fit is downward-closed inside a segment: if a group of size `g` fits with empty tables on both sides, every smaller group fits there too. Plain fit is also downward-closed.
3. Because segments appear in strictly increasing table order, the leftmost segment with `bestPriv >= g` holds the globally lowest private starting index. The same holds for `bestAny >= g` when no private slot exists.
4. A run `[startOffset, startOffset + runLen - 1]` inside segment `segIndex` is maximal, so any interior neighbor is occupied. Boundary padding depends only on `leftNeighborOcc[segIndex]` when `startOffset == 0` and `rightNeighborOcc[segIndex]` when `startOffset + runLen == lengthVal`.
5. Tables before `1` and after the last table do not exist, so both outer flags stay `false`. Placing a group at offsets `[placedStart, placedEnd]` inside `segIndex` can change only `segIndex`, `segIndex - 1`, and `segIndex + 1`.
6. Each segment starts with one untouched run `[0, lengthVal - 1]`. Lazy initialization skips allocating run lists for segments that never change.

This table defines the main layout formulas for zero-based segment index `segIndex`.

| Expression | Meaning |
| :--- | :--- |
| `segmentCount = rowCount + colCount` | Total rows and columns in the chain |
| `pairStride = (rowTables - 1) + (colTables - 1)` | Index jump between consecutive rows |
| `segmentLength(segIndex)` | `rowTables` on even indices, `colTables` on odd |
| `segmentGlobalStart(segIndex)` | Global index of local offset `0` |
| `privLen = runLen - leftPad - rightPad` | Widest private group that fits a run |
| `packRun(startOffset, runLen)` | Packs one run into `(start << 16) or len` |

Together, these formulas compute exact global indices and capacities without storing an array of `20,000,000` tables.

For the sample `3 2 5 3 6` with groups `5, 2, 3, 5, 4, 2`, the five segments span `[1, 5]`, `[5, 7]`, `[7, 11]`, `[11, 13]`, and `[13, 17]`. This table traces every group step by step.

| Group | Size | Mode | Segment | Placement | Output |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 5 | private | 0 (`[1, 5]`) | `[1, 5]` | `1` |
| 2 | 2 | private | 2 (`[7, 11]`) | `[7, 8]` | `7` |
| 3 | 3 | private | 3 (`[11, 13]`) | `[11, 13]` | `11` |
| 4 | 5 | none | none | none | `no` |
| 5 | 4 | plain | 4 (`[13, 17]`) | `[14, 17]` | `14` |
| 6 | 2 | plain | 2 (`[7, 11]`) | `[9, 10]` | `9` |

Notice how group 3 skips segment 2's plain fit at `[9, 11]` and takes the private fit at `[11, 13]`, matching the sample output.

## Code

Bulk input reads stdin once in `64 KiB` chunks and parses non-negative integers by scanning digits in place.

```nim
proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(readChunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(readChunk[0]), bytesRead)
  result = inputData
```

This avoids per-line syscall overhead and keeps parsing allocation-free. `readNextInt` skips whitespace including tabs, blank lines, and `\r\n`, and parses leading zeros cleanly because all inputs are non-negative.

Geometry helpers map every zero-based segment index to its length and first global table index in constant time.

```nim
proc segmentLength(segIndex: int): int {.inline.} =
  if (segIndex and 1) == 0:
    result = rowTables
  else:
    result = colTables

proc segmentGlobalStart(segIndex: int): int {.inline.} =
  let pairIndex = segIndex shr 1
  if (segIndex and 1) == 0:
    result = 1 + pairIndex * pairStride
  else:
    result = 1 + pairIndex * pairStride + rowTables - 1
```

Because adjacent segments share one corner, each row-plus-column pair advances by `(rowTables - 1) + (colTables - 1)` tables.

`findFirstSegment` walks the iterative max segment tree from the root to locate the leftmost segment with capacity at least `neededTables`.

```nim
proc findFirstSegment(treeValues: seq[int16], neededTables: int): int =
  if int(treeValues[1]) < neededTables:
    return -1
  var nodeIndex = 1
  while nodeIndex < treeBase:
    let leftChild = nodeIndex shl 1
    if int(treeValues[leftChild]) >= neededTables:
      nodeIndex = leftChild
    else:
      nodeIndex = leftChild or 1
  result = nodeIndex - treeBase
```

Checking the left child first guarantees the lowest valid segment index. Unused padding leaves hold `0`, so any `neededTables >= 1` never enters them.

`recomputeSegment` derives both private and plain capacities from a segment's empty runs and its two neighbor flags.

```nim
proc recomputeSegment(segIndex: int) =
  let lengthVal = segmentLength(segIndex)
  let leftBlocked = leftNeighborOcc[segIndex]
  let rightBlocked = rightNeighborOcc[segIndex]
  if segTouched[segIndex] == 0'u8:
    let leftPad = if leftBlocked: 1 else: 0
    let rightPad = if rightBlocked: 1 else: 0
    updateTreeLeaf(segIndex, lengthVal - leftPad - rightPad, lengthVal)
    return
  var bestAny = 0
  var bestPriv = 0
  let runCount = segmentRuns[segIndex].len
  for runIndex in 0 ..< runCount:
    let packed = segmentRuns[segIndex][runIndex]
    let startOffset = unpackStart(packed)
    let runLen = unpackLen(packed)
    if runLen > bestAny:
      bestAny = runLen
    let leftPad = if startOffset == 0: (if leftBlocked: 1 else: 0) else: 1
    let rightPad = if startOffset + runLen == lengthVal: (if rightBlocked: 1 else: 0) else: 1
    let privLen = runLen - leftPad - rightPad
    if privLen > bestPriv:
      bestPriv = privLen
  updateTreeLeaf(segIndex, bestPriv, bestAny)
```

Untouched segments skip run allocation and compute both values in `O(1)`. Touched segments iterate only over their remaining non-empty runs.

`placeGroup` claims the lowest valid run inside `segIndex`, splits it into zero, one, or two leftovers, and refreshes any affected neighbor.

```nim
  recomputeSegment(segIndex)
  if segIndex > 0:
    var changedPrev = false
    if placedStart == 0:
      markLastTable(segIndex - 1)
      changedPrev = true
    if placedStart <= 1 and placedEnd >= 1:
      if not rightNeighborOcc[segIndex - 1]:
        rightNeighborOcc[segIndex - 1] = true
        changedPrev = true
    if changedPrev:
      recomputeSegment(segIndex - 1)
  if segIndex + 1 < segmentCount:
    var changedNext = false
    if placedEnd == lengthVal - 1:
      markFirstTable(segIndex + 1)
      changedNext = true
    if placedStart <= lengthVal - 2 and placedEnd >= lengthVal - 2:
      if not leftNeighborOcc[segIndex + 1]:
        leftNeighborOcc[segIndex + 1] = true
        changedNext = true
    if changedNext:
      recomputeSegment(segIndex + 1)
  result = segmentGlobalStart(segIndex) + placedStart
```

The interval checks `placedStart <= 1 and placedEnd >= 1` and `placedStart <= lengthVal - 2 and placedEnd >= lengthVal - 2` handle `Gi = 1`, `Gi = 2`, and full-segment placements uniformly without missing corner-privacy interactions.

The main loop queries the private tree first, falls back to the plain tree, and flushes output in `256 KiB` blocks.

```nim
  for groupIndex in 0 ..< groupCount:
    if not readNextInt(inputData, scanPos, neededTables):
      break
    var targetSegment = findFirstSegment(treePriv, neededTables)
    var requirePrivate = true
    if targetSegment < 0:
      targetSegment = findFirstSegment(treeAny, neededTables)
      requirePrivate = false
    if targetSegment < 0:
      outputBuffer.add "no\n"
    else:
      let answerIndex = placeGroup(targetSegment, neededTables, requirePrivate)
      outputBuffer.add $answerIndex
      outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
```

One final flush writes any trailing bytes left under the `256 KiB` threshold.

## Complexity

Let `K = NH + NV` be the segment count and `L = max(H, V)` be the largest segment length. This table breaks down time and memory per phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O(N)` | `O(input bytes)` |
| Tree build | `O(K)` | `O(K)` |
| Queries (`N` groups) | `O(N (log K + R))` | `O(K + N)` |
| Output buffer | `O(N)` | `O(256 KiB)` |
| Total | `O(K + N (log K + R))` | `O(K + N)` |

Here `R` is the active run count scanned inside the chosen segment (`R <= L / 2`, small on typical segments). Every placement occupies at least one table, so a segment of length `L` receives at most `L` placements across the entire run. A naive per-table scan takes `O(N * K * L)` time, reaching roughly `10^12` steps at the constraints.

Keeping the layout at segment level fits both trees and all run lists in a few megabytes and finishes well inside the limit.
