# MACVSMAG — Machau vs Maggu (SPOJ)

Problem: https://www.spoj.com/problems/MACVSMAG/

## Problem

Given an `N × N` grid, a start cell `A = (Ax, Ay)`, a target cell `B = (Bx, By)`, and `M` blocked book cells, decide whether a 4-directional path connects `A` to `B`. Every cell outside the axis-aligned rectangle spanned by `A` and `B` is also blocked, and any book on `A` or `B` blocks the trip.

The input contains one line with six integers `N`, `M`, `Ax`, `Ay`, `Bx`, `By`, followed by `M` lines with book coordinates `Xi` and `Yi` (duplicates allowed). The output is one line: `YAY MACHAU` when `B` is reachable from `A`, or `MAGGU FOREVER` otherwise.

These bounds define the input size and judge limits.

| Item | Value |
| --- | --- |
| Grid side `N` | `1 ≤ N ≤ 10^9` |
| Book count `M` | `1 ≤ M ≤ 10^5` |
| Coordinates `Ax, Ay, Bx, By, Xi, Yi` | `1..N` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The rectangle can be huge, while the number of books inside it stays at most `10^5`.

Sample input:

```text
1000 2 10 1000 1000 10
1 1
100 100
```

Sample output:

```text
YAY MACHAU
```

## Idea

Think of a blocked book chain as a rope fence that cuts a courtyard from one side wall to the opposite side wall. Flip the rectangle so `A` sits at `(0, 0)` and `B` sits at `(heightSpan, widthSpan)`. Then `A` reaches `B` with 4-way steps if and only if no 8-connected chain of books joins the top-right boundary (`row = 0` or `col = widthSpan`) to the bottom-left boundary (`col = 0` or `row = heightSpan`).

The program packs each in-bounds book into one 60-bit integer, sorts them with 4-pass radix sort, removes duplicates, and links 8-adjacent books with iterative union-find (a disjoint-set table with path halving). Sorting and sweeping visit each book a constant number of times, so the work scales linearly with `M`. Scanning the grid directly would touch up to `10^18` cells and fail immediately.

Track only the `M` books, never the empty grid cells.

## Why It Works

Four facts guarantee the reduction matches direct 4-way reachability on the rectangle.

1. Reflecting coordinates leaves both 4-adjacency and 8-adjacency unchanged, so moving `A` to `(0, 0)` and `B` to `(heightSpan, widthSpan)` preserves the answer.
2. On a square grid, a 4-way path cannot squeeze diagonally between two books at `(r, c)` and `(r + 1, c + 1)`, so the dual barrier uses 8-way adjacency.
3. Both corners `(0, 0)` and `(heightSpan, widthSpan)` belong to both boundary sets, so a book on `A` or `B` triggers a length-0 barrier (`touchBoth`).
4. Any zero-height or zero-width strip merges the two opposite sides into one line, so any single book inside the strip sets both boundary bits immediately.

Each bitmask flag tracks which sides an 8-connected book cluster touches.

| Term | Meaning |
| --- | --- |
| `packedKey = (normX shl 30) or normY` | Unique sortable 60-bit key because `0 ≤ normX, normY < 10^9 < 2^30` |
| `touchTopRight = 1` | Cluster touches `normX = 0` or `normY = widthSpan` |
| `touchBottomLeft = 2` | Cluster touches `normY = 0` or `normX = heightSpan` |
| `touchBoth = 3` | Cluster connects both sides and blocks all 4-way paths |

A cluster stops the search as soon as its combined mask equals `3`.

Consider this normalized `4 × 4` rectangle (`heightSpan = 3`, `widthSpan = 3`) with books at `(0, 2)`, `(1, 1)`, and `(2, 0)`.

```text
A . # .
. # . .
# . . .
. . . B
```

The sweep processes the three sorted books in row-major order.

| Step | Book `(normX, normY)` | Initial mask | Link | Resulting mask |
| --- | --- | --- | --- | --- |
| `0` | `(0, 2)` | `1` | none | `1` |
| `1` | `(1, 1)` | `0` | joins `(0, 2)` | `1` |
| `2` | `(2, 0)` | `2` | joins `(1, 1)` | `3` (stop) |

The merged mask reaches `3` at step `2`, so the output is `MAGGU FOREVER`.

## Code

Bulk input and output buffers: reads stdin in `256 KiB` chunks and flushes stdout once per run.

```nim
proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool {.inline.} =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readNextInt(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0'i64
  while ch >= '0' and ch <= '9':
    acc = acc * 10'i64 + int64(ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeText(text: string) =
  let textLen = text.len
  if outputPos + textLen > outputBufSize:
    flushOutput()
  for idx in 0 ..< textLen:
    outputBuf[outputPos] = text[idx]
    inc outputPos
```

`readNextInt` skips any byte `<= ' '`, so blank lines, tabs, and CRLF line endings parse cleanly. Leading zeros accumulate as `0` and never overflow 64-bit `acc`. Total I/O cost is linear in the input byte count.

Iterative 4-pass radix sort: orders up to `10^5` 60-bit packed coordinates in row-major order.

```nim
proc radixPass(src: var array[maxBooks, int64],
               dst: var array[maxBooks, int64],
               count: int, shift: int) =
  for bucket in 0 ..< radixSize:
    bucketCounts[bucket] = 0'i32
  for idx in 0 ..< count:
    let bucket = int((src[idx] shr shift) and radixMask)
    inc bucketCounts[bucket]
  var runningSum = 0'i32
  for bucket in 0 ..< radixSize:
    let freq = bucketCounts[bucket]
    bucketCounts[bucket] = runningSum
    runningSum += freq
  for idx in 0 ..< count:
    let keyVal = src[idx]
    let bucket = int((keyVal shr shift) and radixMask)
    let destIdx = int(bucketCounts[bucket])
    dst[destIdx] = keyVal
    bucketCounts[bucket] = int32(destIdx + 1)

proc sortKeys(count: int) =
  if count <= 1:
    return
  radixPass(packedKeys, scratchKeys, count, 0)
  radixPass(scratchKeys, packedKeys, count, radixBits)
  radixPass(packedKeys, scratchKeys, count, radixBits * 2)
  radixPass(scratchKeys, packedKeys, count, radixBits * 3)
```

Four 15-bit passes cover all 60 bits and return the sorted result into `packedKeys`. Unlike hash tables or quicksort, radix sort has no collision or pivot worst case. Each pass runs in `O(keptCount + 32768)` time.

Iterative union-find: merges 8-adjacent book clusters and combines their two-bit boundary masks.

```nim
proc findRoot(nodeIdx: int): int =
  var curr = nodeIdx
  while parentIdx[curr] != int32(curr):
    let nextParent = int(parentIdx[curr])
    parentIdx[curr] = parentIdx[nextParent]
    curr = nextParent
  result = curr

proc unionNodes(firstIdx, secondIdx: int): bool =
  var rootA = findRoot(firstIdx)
  var rootB = findRoot(secondIdx)
  if rootA == rootB:
    return false
  if compSize[rootA] < compSize[rootB]:
    let swapRoot = rootA
    rootA = rootB
    rootB = swapRoot
  parentIdx[rootB] = int32(rootA)
  compSize[rootA] += compSize[rootB]
  let mergedMask = edgeMask[rootA] or edgeMask[rootB]
  edgeMask[rootA] = mergedMask
  result = mergedMask == touchBoth
```

Path halving and union by size avoid recursion and keep stack usage constant. Returning `mergedMask == touchBoth` lets the caller exit on the first blocking merge. Each call runs in near-constant amortized time.

Normalization and sliding-window sweep: keeps books inside the rectangle, deduplicates them, and checks four preceding 8-neighbor slots.

```nim
  var minX = startX
  var maxX = endX
  var flipX = false
  if startX > endX:
    minX = endX
    maxX = startX
    flipX = true

  var minY = startY
  var maxY = endY
  var flipY = false
  if startY > endY:
    minY = endY
    maxY = startY
    flipY = true

  let heightSpan = maxX - minX
  let widthSpan = maxY - minY
  var keptCount = 0

  for bookIdx in 0 ..< int(bookCount):
    var bookX = 0'i64
    var bookY = 0'i64
    if not readNextInt(bookX) or not readNextInt(bookY):
      break
    if bookX < minX or bookX > maxX or bookY < minY or bookY > maxY:
      continue
    let normX = if flipX: maxX - bookX else: bookX - minX
    let normY = if flipY: maxY - bookY else: bookY - minY
    if (normX == 0'i64 and normY == 0'i64) or
       (normX == heightSpan and normY == widthSpan):
      return false
    if heightSpan == 0'i64 or widthSpan == 0'i64:
      return false
    packedKeys[keptCount] = (normX shl coordBits) or normY
    inc keptCount

  if keptCount == 0:
    return true

  sortKeys(keptCount)

  var uniqueCount = 0
  for idx in 0 ..< keptCount:
    let currKey = packedKeys[idx]
    if uniqueCount == 0 or currKey != packedKeys[uniqueCount - 1]:
      packedKeys[uniqueCount] = currKey
      inc uniqueCount

  var prevRowPtr = 0
  for idx in 0 ..< uniqueCount:
    let currKey = packedKeys[idx]
    let currX = currKey shr coordBits
    let currY = currKey and coordMask
    var mask = 0'u8
    if currX == 0'i64 or currY == widthSpan:
      mask = mask or touchTopRight
    if currY == 0'i64 or currX == heightSpan:
      mask = mask or touchBottomLeft
    parentIdx[idx] = int32(idx)
    compSize[idx] = 1'i32
    edgeMask[idx] = mask
    if mask == touchBoth:
      return false

    if idx > 0:
      let leftKey = packedKeys[idx - 1]
      if (leftKey shr coordBits) == currX and (leftKey and coordMask) == currY - 1'i64:
        if unionNodes(idx, idx - 1):
          return false

    if currX > 0'i64:
      let targetRow = currX - 1'i64
      let minCol = currY - 1'i64
      let maxCol = currY + 1'i64
      while prevRowPtr < idx:
        let prevKey = packedKeys[prevRowPtr]
        let prevX = prevKey shr coordBits
        if prevX > targetRow:
          break
        if prevX == targetRow and (prevKey and coordMask) >= minCol:
          break
        inc prevRowPtr
      var scanPtr = prevRowPtr
      while scanPtr < idx:
        let prevKey = packedKeys[scanPtr]
        let prevX = prevKey shr coordBits
        if prevX > targetRow:
          break
        let prevY = prevKey and coordMask
        if prevY > maxCol:
          break
        if unionNodes(idx, scanPtr):
          return false
        inc scanPtr
```

`prevRowPtr` moves only forward because `(currX - 1, currY - 1)` grows strictly with `idx`. `scanPtr` inspects at most three points per book: `(currX - 1, currY - 1)`, `(currX - 1, currY)`, and `(currX - 1, currY + 1)`. The entire sweep runs in linear time over the deduplicated books.

## Complexity

Let `M` be the number of books and `B = 2^15 = 32768` be the radix bucket count.

| Phase | Time | Space |
| --- | --- | --- |
| Read, filter, and pack books | `O(M)` | `O(M)` |
| 4-pass radix sort | `O(M + B)` | `O(M + B)` |
| Deduplicate sorted keys | `O(M)` | `O(1)` |
| Monotonic neighbor sweep + union-find | `O(M α(M))` | `O(M)` |
| Total | `O(M α(M) + B)` | `O(M + B)` |

Here `α(M)` is the inverse Ackermann function, which stays at most `4` for `M ≤ 10^5`. A direct grid search on `N = 10^9` needs `O(N^2)` time and memory, which is infeasible.

Total work depends only on `M`, never on `N`.
