# NWERC11D — Piece it together (SPOJ)

https://www.spoj.com/problems/NWERC11D/

## Problem

You receive a grid of black (`B`), white (`W`), and empty (`.`) squares.
Decide whether non-overlapping L-shaped pieces cover every `B` and `W` square exactly, leaving `.` squares uncovered.
Each piece has one `B` corner square plus one vertical `W` neighbor and one horizontal `W` neighbor, in any rotation.

Input starts with `t`, the number of test cases (`t <= 100`).
Each test case gives grid dimensions `n` and `m`, then `n` lines of `m` characters from `B`, `W`, and `.`.
Each grid contains at least one `B` or `W` square, and output prints `YES` or `NO` on its own line per case.

The table lists the problem bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Test cases `t` | `1 <= t <= 100` |
| Grid size `n`, `m` | `1 <= n, m <= 500` |
| Cells per grid | at most `250,000` |
| Time limit | `4.868 s` |
| Source size | `50,000 B` |
| Memory limit | `1536 MB` |

Every case uses a single line containing `YES` or `NO` with a trailing newline.

Sample input:

```
2
3 4
BWW.
WWBW
..WB
3 3
W..
BW.
WBW
```

Sample output:

```
YES
NO
```

## Idea

Solve this like crossing off forced moves on a Sudoku board until only tied pairs remain.
Split each `B` square into vertical and horizontal `W` requests to build a bipartite (two-sided) graph.
Match every single-option node; if none empties out, the leftover 2-regular (degree 2) graph always tiles.

Each `B` axis and each `W` square is pushed onto a queue and matched at most once, so the work is constant per grid cell.
A naive backtracking search tries up to four rotations per `B` square and grows exponentially with grid size.
Degree-1 peeling decides every `500 x 500` grid in one linear pass with no recursion.

## Why It Works

1. Every L-piece uses exactly one `B` square and two `W` squares, so any valid tiling requires `whiteCount = 2 * blackCount`.
2. For each `B` square, its vertical candidates (up and down) and horizontal candidates (left and right) are disjoint sets of `W` squares.
3. A valid tiling equals a perfect matching between the `2 * blackCount` black axes and the `whiteCount` white squares.
4. Any vertex with degree 0 proves no perfect matching exists, because that axis or `W` square has no legal partner.
5. Any vertex with degree 1 has only one legal edge, so every valid matching must pick that edge and remove both endpoints.
6. When no degree-0 or degree-1 vertex remains, each matched step removed one vertex from each side, so both remaining sides still have equal size `k`.
7. Every remaining black axis had at most two neighbors originally, so every remaining black axis now has degree exactly 2.
8. The remaining edge count is `2 * k` and each `W` square has degree at least 2, so every `W` square has degree 2.
9. Every connected component of a 2-regular bipartite graph is an even cycle, which has a perfect matching by taking alternating edges.

The table maps each bitmask field to the graph edges it tracks on a padded grid.

| Array | Bits | Role |
| :--- | :--- | :--- |
| `axisMask` | `1, 2` | Vertical `W` options (`up`, `down`) for a `B` square |
| `axisMask` | `4, 8` | Horizontal `W` options (`left`, `right`) for a `B` square |
| `axisMask` | `16, 32` | Done flags for the vertical and horizontal axes |
| `whiteMask` | `1, 2, 4, 8` | Adjacent `B` axes (`north`, `south`, `west`, `east`) |
| `whiteMask` | `16` | Done flag once a `W` square is matched |

Adding a one-cell border of `.` around the grid removes boundary checks on all four neighbor offsets.

Sample 1 (`3 x 4`, 3 black squares = 6 axes, 6 white squares) produces this peeling trace:

```
Grid 3x4: 3 black (6 axes), 6 white
Step 1 (A forced): match (0, 0, 'H') <-> (0, 1)
Step 2 (A forced): match (0, 0, 'V') <-> (1, 0)
Step 3 (A forced): match (2, 3, 'H') <-> (2, 2)
Step 4 (A forced): match (1, 2, 'V') <-> (0, 2)
Step 5 (A forced): match (2, 3, 'V') <-> (1, 3)
Step 6 (A forced): match (1, 2, 'H') <-> (1, 1)
DONE: 6 matched, remaining 2-regular 0
```

All six axes match cleanly, so Sample 1 outputs `YES`.

Sample 2 (`3 x 3`, 2 black squares = 4 axes, 4 white squares) fails at the first step:

```
Grid 3x3: 2 black (4 axes), 4 white
Step 1 (A forced): match (1, 0, 'H') <-> (1, 1)
FAIL: axis (2, 1, 'V') has 0 white neighbors
```

Black square `(1, 0)` claims `(1, 1)` horizontally, leaving `(2, 1)` with no vertical `W` neighbor, so Sample 2 outputs `NO`.

## Code

Bulk input reads stdin once into a single buffer and scans tokens without allocations.

```nim
proc readAllInput(): string =
  result = newStringOfCap(1 shl 20)
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + bytesRead)
    copyMem(addr result[prevLen], addr chunk[0], bytesRead)
```

`readAllInput` reads in `256 KiB` chunks until EOF, keeping syscalls proportional to input size.
Each byte in `inputData` is copied once in total `O(input bytes)` time.

The digit and grid scanners skip whitespace and line endings cleanly across `CRLF`, tabs, and blank lines.

```nim
proc nextInt(inputData: string; scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen and (int(inputData[scanPos]) < firstDigitValue or int(inputData[scanPos]) > lastDigitValue):
    inc scanPos
  var value = 0
  while scanPos < dataLen:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  value

proc nextGridKind(inputData: string; scanPos: var int): uint8 =
  let dataLen = inputData.len
  while scanPos < dataLen:
    let ch = inputData[scanPos]
    inc scanPos
    if ch == '.':
      return cellEmpty
    if ch == 'B':
      return cellBlack
    if ch == 'W':
      return cellWhite
  return cellEmpty
```

`nextInt` parses non-negative integers by advancing `scanPos` past separators without allocating strings.
`nextGridKind` ignores any byte outside `.`, `B`, and `W`, protecting against trailing spaces and `\r`.

The output buffer batches answers and flushes in `256 KiB` blocks.

```nim
proc flushBuffer(outputBuffer: var string) {.inline.} =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc appendLine(outputBuffer: var string; text: string) {.inline.} =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    flushBuffer(outputBuffer)
```

`setLen(0)` reuses the allocated string capacity on every flush.
Total output work is `O(t)`.

Edge deletion updates neighbor bitmasks and pushes newly forced nodes onto `workQueue`.

```nim
proc removeFromWhite(
  whiteMask: var seq[uint8];
  workQueue: var seq[int32];
  queueTail: var int;
  whiteCell: int;
  clearBit: uint8
): bool {.inline.} =
  let curMask = whiteMask[whiteCell]
  if (curMask and bitWhiteDone) != 0'u8:
    return true
  let nextMask = curMask and (not clearBit)
  if nextMask == curMask:
    return true
  whiteMask[whiteCell] = nextMask
  if nextMask == 0'u8:
    return false
  if (nextMask and (nextMask - 1'u8)) == 0'u8:
    workQueue[queueTail] = int32((whiteCell shl 2) or kindWhite)
    inc queueTail
  return true

proc removeFromAxis(
  axisMask: var seq[uint8];
  workQueue: var seq[int32];
  queueTail: var int;
  blackCell: int;
  clearBit: uint8;
  axisKind: int
): bool {.inline.} =
  let curMask = axisMask[blackCell]
  let doneBit = if axisKind == kindVert: bitVertDone else: bitHorizDone
  if (curMask and doneBit) != 0'u8:
    return true
  let nextMask = curMask and (not clearBit)
  if nextMask == curMask:
    return true
  axisMask[blackCell] = nextMask
  let pairBits = if axisKind == kindVert: (nextMask and vertMaskBits) else: (nextMask and horizMaskBits)
  if pairBits == 0'u8:
    return false
  if (pairBits and (pairBits - 1'u8)) == 0'u8:
    workQueue[queueTail] = int32((blackCell shl 2) or axisKind)
    inc queueTail
  return true
```

Checking `nextMask and (nextMask - 1)` tests whether exactly one bit remains in constant time.
The `nextMask == curMask` guard avoids duplicate queue pushes, keeping queue entries bounded by `2 * blackCount + whiteCount`.

`matchPair` marks both endpoints done before clearing their remaining incident edges.

```nim
proc matchPair(
  axisMask: var seq[uint8];
  whiteMask: var seq[uint8];
  workQueue: var seq[int32];
  queueTail: var int;
  blackCell: int;
  whiteCell: int;
  axisKind: int;
  stride: int
): bool {.inline.} =
  let doneBit = if axisKind == kindVert: bitVertDone else: bitHorizDone
  let oldAxis = axisMask[blackCell]
  let oldWhite = whiteMask[whiteCell]
  if (oldAxis and doneBit) != 0'u8 or (oldWhite and bitWhiteDone) != 0'u8:
    return false
  axisMask[blackCell] = oldAxis or doneBit
  whiteMask[whiteCell] = oldWhite or bitWhiteDone
  if axisKind == kindVert:
    if (oldAxis and bitVertUp) != 0'u8:
      if not removeFromWhite(whiteMask, workQueue, queueTail, blackCell - stride, bitFromSouth):
        return false
    if (oldAxis and bitVertDown) != 0'u8:
      if not removeFromWhite(whiteMask, workQueue, queueTail, blackCell + stride, bitFromNorth):
        return false
  else:
    if (oldAxis and bitHorizLeft) != 0'u8:
      if not removeFromWhite(whiteMask, workQueue, queueTail, blackCell - 1, bitFromEast):
        return false
    if (oldAxis and bitHorizRight) != 0'u8:
      if not removeFromWhite(whiteMask, workQueue, queueTail, blackCell + 1, bitFromWest):
        return false
  if (oldWhite and bitFromNorth) != 0'u8:
    if not removeFromAxis(axisMask, workQueue, queueTail, whiteCell - stride, bitVertDown, kindVert):
      return false
  if (oldWhite and bitFromSouth) != 0'u8:
    if not removeFromAxis(axisMask, workQueue, queueTail, whiteCell + stride, bitVertUp, kindVert):
      return false
  if (oldWhite and bitFromWest) != 0'u8:
    if not removeFromAxis(axisMask, workQueue, queueTail, whiteCell - 1, bitHorizRight, kindHoriz):
      return false
  if (oldWhite and bitFromEast) != 0'u8:
    if not removeFromAxis(axisMask, workQueue, queueTail, whiteCell + 1, bitHorizLeft, kindHoriz):
      return false
  return true
```

Setting both done bits first lets the cleanup loops skip the matched pair without extra branch checks.
Each match inspects at most two `W` neighbors and four `B` neighbors, giving `O(1)` work per matched edge.

`solveCase` pads the grid, checks counts, seeds degree-1 items into `workQueue`, and runs the peeling loop.

```nim
proc solveCase(
  inputData: string;
  scanPos: var int;
  gridKind: var seq[uint8];
  axisMask: var seq[uint8];
  whiteMask: var seq[uint8];
  workQueue: var seq[int32]
): bool =
  let height = nextInt(inputData, scanPos)
  let width = nextInt(inputData, scanPos)
  let stride = width + 2
  let lastRowOffset = (height + 1) * stride
  for col in 0 ..< stride:
    gridKind[col] = cellEmpty
    gridKind[lastRowOffset + col] = cellEmpty
  var blackCount = 0
  var whiteCount = 0
  for row in 1 .. height:
    let rowBase = row * stride
    gridKind[rowBase] = cellEmpty
    gridKind[rowBase + width + 1] = cellEmpty
    for col in 1 .. width:
      let kind = nextGridKind(inputData, scanPos)
      gridKind[rowBase + col] = kind
      if kind == cellBlack:
        inc blackCount
      elif kind == cellWhite:
        inc whiteCount
  if whiteCount != blackCount * 2:
    return false
  if blackCount == 0:
    return true
  var queueTail = 0
  for row in 1 .. height:
    let rowBase = row * stride
    for col in 1 .. width:
      let cell = rowBase + col
      let kind = gridKind[cell]
      if kind == cellBlack:
        var mask = 0'u8
        if gridKind[cell - stride] == cellWhite:
          mask = mask or bitVertUp
        if gridKind[cell + stride] == cellWhite:
          mask = mask or bitVertDown
        let vertBits = mask and vertMaskBits
        if vertBits == 0'u8:
          return false
        if gridKind[cell - 1] == cellWhite:
          mask = mask or bitHorizLeft
        if gridKind[cell + 1] == cellWhite:
          mask = mask or bitHorizRight
        let horizBits = mask and horizMaskBits
        if horizBits == 0'u8:
          return false
        axisMask[cell] = mask
        if (vertBits and (vertBits - 1'u8)) == 0'u8:
          workQueue[queueTail] = int32((cell shl 2) or kindVert)
          inc queueTail
        if (horizBits and (horizBits - 1'u8)) == 0'u8:
          workQueue[queueTail] = int32((cell shl 2) or kindHoriz)
          inc queueTail
      elif kind == cellWhite:
        var mask = 0'u8
        if gridKind[cell - stride] == cellBlack:
          mask = mask or bitFromNorth
        if gridKind[cell + stride] == cellBlack:
          mask = mask or bitFromSouth
        if gridKind[cell - 1] == cellBlack:
          mask = mask or bitFromWest
        if gridKind[cell + 1] == cellBlack:
          mask = mask or bitFromEast
        if mask == 0'u8:
          return false
        whiteMask[cell] = mask
        if (mask and (mask - 1'u8)) == 0'u8:
          workQueue[queueTail] = int32((cell shl 2) or kindWhite)
          inc queueTail
  var queueHead = 0
  while queueHead < queueTail:
    let item = int(workQueue[queueHead])
    inc queueHead
    let cell = item shr 2
    let itemKind = item and kindMask
    if itemKind == kindVert:
      let curMask = axisMask[cell]
      if (curMask and bitVertDone) != 0'u8:
        continue
      let bits = curMask and vertMaskBits
      if bits == bitVertUp:
        if not matchPair(axisMask, whiteMask, workQueue, queueTail, cell, cell - stride, kindVert, stride):
          return false
      elif bits == bitVertDown:
        if not matchPair(axisMask, whiteMask, workQueue, queueTail, cell, cell + stride, kindVert, stride):
          return false
      else:
        return false
    elif itemKind == kindHoriz:
      let curMask = axisMask[cell]
      if (curMask and bitHorizDone) != 0'u8:
        continue
      let bits = curMask and horizMaskBits
      if bits == bitHorizLeft:
        if not matchPair(axisMask, whiteMask, workQueue, queueTail, cell, cell - 1, kindHoriz, stride):
          return false
      elif bits == bitHorizRight:
        if not matchPair(axisMask, whiteMask, workQueue, queueTail, cell, cell + 1, kindHoriz, stride):
          return false
      else:
        return false
    else:
      let curMask = whiteMask[cell]
      if (curMask and bitWhiteDone) != 0'u8:
        continue
      let bits = curMask and whiteMaskBits
      if bits == bitFromNorth:
        if not matchPair(axisMask, whiteMask, workQueue, queueTail, cell - stride, cell, kindVert, stride):
          return false
      elif bits == bitFromSouth:
        if not matchPair(axisMask, whiteMask, workQueue, queueTail, cell + stride, cell, kindVert, stride):
          return false
      elif bits == bitFromWest:
        if not matchPair(axisMask, whiteMask, workQueue, queueTail, cell - 1, cell, kindHoriz, stride):
          return false
      elif bits == bitFromEast:
        if not matchPair(axisMask, whiteMask, workQueue, queueTail, cell + 1, cell, kindHoriz, stride):
          return false
      else:
        return false
  return true
```

Stale queue entries whose endpoint is already matched exit early via the done bit.
The loop runs at most `4 * blackCount` iterations, and every grid cell uses reused global buffers.

`main` allocates all reusable arrays once and loops over the `caseCount` grids.

```nim
proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = nextInt(inputData, scanPos)
  var gridKind = newSeq[uint8](maxPaddedCells)
  var axisMask = newSeq[uint8](maxPaddedCells)
  var whiteMask = newSeq[uint8](maxPaddedCells)
  var workQueue = newSeq[int32](queueCapacity)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIndex in 0 ..< caseCount:
    if solveCase(inputData, scanPos, gridKind, axisMask, whiteMask, workQueue):
      appendLine(outputBuffer, "YES\n")
    else:
      appendLine(outputBuffer, "NO\n")
  flushBuffer(outputBuffer)
```

Allocating `gridKind`, `axisMask`, `whiteMask`, and `workQueue` outside the loop prevents per-case heap churn.

## Complexity

Total work is strictly linear in the input grid area, using constant extra memory beyond the input buffer.

The table breaks down time and space across each phase for one `n x m` grid and total across `t` cases.

| Phase | Time | Extra space |
| :--- | :--- | :--- |
| Bulk read & scan | `O(n * m)` | `O(input bytes)` |
| Pad & count grid | `O(n * m)` | `O(n * m)` |
| Build masks & seed queue | `O(n * m)` | `O(n * m)` |
| Degree-1 peeling loop | `O(n * m)` | `O(n * m)` |
| Total per case | `O(n * m)` | `O(max n * max m)` |
| Total across `t` cases | `O(sum n * m)` | `O(input bytes + max n * max m)` |

Naive backtracking tries up to four rotations per `B` square (`O(4^(n*m/3))`) and times out on even small dense grids.
Linear-time peeling handles all 100 maximum grids effortlessly in one flat pass per case.
