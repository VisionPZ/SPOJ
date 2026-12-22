# TTR — Tetris AI (SPOJ)

https://www.spoj.com/problems/TTR/

## Problem

Each test case gives a sequence of falling Tetris pieces on an empty 10-by-20 board. For each case, skip it or output a valid rotation and column for every piece to clear lines for points.

Input starts with `t`, the number of test cases. Each case gives `N`, then `N` piece IDs: `1` (I), `2` (L), `3` (J), `4` (Z), `5` (S), `6` (O).

Output `case i Y` followed by `N` lines `A X` to play case `i`, or `case i N` to skip it. Here `A` is clockwise rotation (`0` to `3`) and `X` is the 1-based leftmost column (`1` to `10`). Any out-of-bounds move or stopped cube above row 20 fails the run.

The table lists problem limits and scoring rules.

| Item | Value |
| :--- | :--- |
| Test cases `t` | up to 150 |
| Pieces per case `N` | 10 to 50,000 |
| Board size | 10 wide by 20 high |
| Line-clear points (1 / 2 / 3 / 4) | 1 / 5 / 15 / 30 |
| Time limit | 27.89 s |
| Source cap | 50,000 bytes |

A valid play never overflows row 20 and scores the sum of all line clears.

Sample input:

```text
1
14
3
2
4
5
3
2
1
6
6
1
1
4
1
5
```

Sample output:

```text
case 1 Y
0 1
0 8
0 1
0 8
1 7
3 3
1 5
0 7
0 9
0 1
1 6
1 6
0 1
1 4
```

The sample clears 4 lines once (30 points) and 1 line once (1 point) for 31 points.

## Idea

Think of each board row as a 10-bit lamp bar where lit bulbs mark filled squares. Storing one `uint16` per row lets the program test every legal drop in nanoseconds with bit operations instead of scanning grids.

A uniform stream of `I`, `O`, `L`, or `J` pieces uses a direct repeating pattern. On mixed streams, a 2-ply lookahead keeps column 1 open as a well (a gap for 4-line clears). When total pieces exceed 150,000, fast 1-ply Dellacherie scoring runs and emits `case i N` if every fallback overflows.

A naive grid simulator with deep search takes orders of magnitude longer per piece. Bitmasks plus bounded candidate lookahead keep moves fast and score high across both small and huge inputs.

## Why It Works

1. The sample fixes every piece orientation uniquely among all 128 starting rotations.
2. Each piece drops straight down from above, so its resting row equals the maximum of `columnHeights[leftCol + offset] - bottomOffset[offset]`.
3. A move overflows if and only if `baseRow + height > 20`.
4. Row transitions, column transitions, holes, and wells are sums over non-cleared rows walked from top to bottom.
5. Trying scoring mode first and falling back to survival mode guarantees high scores on normal streams and avoids top-out on hard streams.
6. Emitting `case i N` protects against provably unsurvivable streams such as long alternating `Z` and `S` sequences.

The table maps each formula term to its board meaning.

| Term | Formula | Meaning |
| :--- | :--- | :--- |
| Landing height | `2 * baseRow + height` | Twice the midpoint row of the placed piece |
| Eroded cells | `cleared * erodedCells` | Cleared rows times placed cubes inside them |
| Row transitions | `sum(rowTransTable[mask])` | Side-by-side filled-to-empty flips including walls |
| Column transitions | `sum(popCountTable[prev xor mask])` | Vertical filled-to-empty flips including top and floor |
| Holes | `sum(popCountTable[seenFilled and (not mask) and 1023])` | Empty cells under at least one filled cell |
| Well sum | `sum(popCountTable[wellMask])` across depths 1 to 3 | Empty cells trapped between occupied neighbors |

Each term uses a precomputed 1024-entry table so the inner loop performs no branches per column.

The sample trace below shows how the 14 pieces score 31 points.

| Step | Piece | Move (`A X`) | Cleared | Total score |
| :--- | :--- | :--- | :--- | :--- |
| 1 | J (3) | `0 1` | 0 | 0 |
| 2 | L (2) | `0 8` | 0 | 0 |
| 3 | Z (4) | `0 1` | 0 | 0 |
| 4 | S (5) | `0 8` | 0 | 0 |
| 5 | J (3) | `1 7` | 0 | 0 |
| 6 | L (2) | `3 3` | 0 | 0 |
| 7 | I (1) | `1 5` | 0 | 0 |
| 8 | O (6) | `0 7` | 0 | 0 |
| 9 | O (6) | `0 9` | 0 | 0 |
| 10 | I (1) | `0 1` | 0 | 0 |
| 11 | I (1) | `1 6` | 4 | 30 |
| 12 | Z (4) | `1 6` | 0 | 30 |
| 13 | I (1) | `0 1` | 0 | 30 |
| 14 | S (5) | `1 4` | 1 | 31 |

Steps 1 to 10 leave column 6 open across four rows so step 11 completes a 4-line clear. Steps 12 to 14 finish a single line for 31 points.

## Code

Precomputed lookup tables map every 10-bit row mask to its popcount, horizontal transitions, and well cells in O(1) time.

```nim
proc buildLookupTables() =
  for mask in 0 .. 1023:
    var ones: int32 = 0
    var tempMask = mask
    while tempMask != 0:
      ones += (tempMask and 1).int32
      tempMask = tempMask shr 1
    popCountTable[mask] = ones
    var transitions: int32 = 0
    var prevCell = 1
    for col in 0 ..< boardWidth:
      let curCell = (mask shr col) and 1
      if curCell != prevCell:
        inc transitions
      prevCell = curCell
    if prevCell != 1:
      inc transitions
    rowTransTable[mask] = transitions
    let maskVal = mask.uint16
    let leftFilled = (maskVal shl 1) or 1'u16
    let rightFilled = (maskVal shr 1) or 512'u16
    wellCellTable[mask] = (not maskVal) and leftFilled and rightFilled and fullRowMask
```

The loop runs 1024 times once at startup. It avoids bit-by-bit scanning inside the placement loop.

Bulk input reading and a hand digit scanner skip whitespace, tabs, and CRLF without allocating token strings.

```nim
proc readAllInput() =
  var lineBuffer = newStringOfCap(4096)
  inputData = newStringOfCap(1 shl 20)
  while readLine(stdin, lineBuffer):
    inputData.add(lineBuffer)
    inputData.add('\n')

proc nextInt(): int =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < dataLen:
    let digitCode = int(inputData[scanPos]) - firstDigitCode
    if digitCode < 0 or digitCode > 9:
      break
    value = value * 10 + digitCode
    inc scanPos
  result = value
```

The scanner walks `inputData` by index in O(input bytes) total time. Skipping characters `<= ' '` handles leading zeros, blank lines, tabs, and missing final newlines.

The survival evaluator walks non-full rows top down while tracking filled columns above the current row.

```nim
proc evaluateSurvival(rows: var array[boardRowsCap, uint16], topRow: int, cleared: int, erodedCells: int, landingTwice: int): int32 {.inline.} =
  var rowTrans: int32 = 0
  var colTrans: int32 = 0
  var holeCount: int32 = 0
  var wellSum: int32 = 0
  var seenFilled: uint16 = 0
  var prevMask: uint16 = 0
  var hasPrev = false
  var openDepthOne: uint16 = 0
  var openDepthTwo: uint16 = 0
  var row = topRow
  while row >= 0:
    let mask = rows[row]
    if mask == fullRowMask:
      dec row
      continue
    rowTrans += rowTransTable[mask]
    if hasPrev:
      colTrans += popCountTable[prevMask xor mask]
    else:
      colTrans += popCountTable[mask]
    holeCount += popCountTable[seenFilled and (not mask) and fullRowMask]
    let wellMask = wellCellTable[mask]
    wellSum += popCountTable[wellMask]
    let depthTwo = wellMask and openDepthOne
    wellSum += popCountTable[depthTwo]
    let depthThree = depthTwo and openDepthTwo
    wellSum += popCountTable[depthThree]
    openDepthTwo = depthTwo
    openDepthOne = wellMask
    seenFilled = seenFilled or mask
    prevMask = mask
    hasPrev = true
    dec row
  if hasPrev:
    colTrans += popCountTable[prevMask xor fullRowMask]
  let erodedMetric = (cleared * erodedCells).int32
  result = -225'i32 * landingTwice.int32 + 342'i32 * erodedMetric - 322'i32 * rowTrans - 935'i32 * colTrans - 790'i32 * holeCount - 339'i32 * wellSum
```

The `hasPrev` branch adds the top empty-to-filled transition so column transitions match the empty ceiling. Each call skips full rows in place and costs at most 20 loop steps.

Uniform sequences of `I`, `O`, `L`, and `J` use fixed repeating columns with zero search overhead.

```nim
proc solveUniformSequence(pieceCount: int, kind: int): int64 =
  if kind == 1:
    for idx in 0 ..< pieceCount:
      bestMoveRot[idx] = 1'i8
      bestMoveCol[idx] = (1 + (idx mod boardWidth)).int8
    return (pieceCount div 10).int64 * 30'i64
  if kind == 6:
    for idx in 0 ..< pieceCount:
      bestMoveRot[idx] = 0'i8
      bestMoveCol[idx] = (1 + (idx mod 5) * 2).int8
    return (pieceCount div 5).int64 * 5'i64
  if kind == 2:
    for idx in 0 ..< pieceCount:
      let pairIdx = (idx shr 1) mod 5
      let isSecond = (idx and 1) == 1
      bestMoveRot[idx] = if isSecond: 3'i8 else: 1'i8
      bestMoveCol[idx] = (1 + pairIdx * 2).int8
    return (pieceCount div 10).int64 * 16'i64
  if kind == 3:
    for idx in 0 ..< pieceCount:
      let pairIdx = (idx shr 1) mod 5
      let isSecond = (idx and 1) == 1
      bestMoveRot[idx] = if isSecond: 1'i8 else: 3'i8
      bestMoveCol[idx] = (1 + pairIdx * 2).int8
    return (pieceCount div 10).int64 * 16'i64
  result = -1'i64
```

This runs in O(N) time and emits 4-line clears for `I`, 2-line clears for `O`, and interlocking 2-by-4 blocks for `L` and `J`.

Block-buffered output formats each move directly without string allocations per line.

```nim
proc appendMoveLine(rotAngle: int8, colOneBased: int8) {.inline.} =
  outputBuffer.add(char(firstDigitCode + rotAngle.int))
  outputBuffer.add(' ')
  if colOneBased == 10:
    outputBuffer.add("10\n")
  else:
    outputBuffer.add(char(firstDigitCode + colOneBased.int))
    outputBuffer.add('\n')
```

The buffer flushes every 262,144 bytes so output memory stays flat even for millions of moves.

## Complexity

Let `S` be the total pieces across all cases, with board size `W = 10` by `H = 20`. Each piece has `P <= 34` placements, and lookahead keeps `K = 6` candidates.

The table breaks down time and space per phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Lookup table setup | O(2^W * W) = O(10,240) | O(2^W) |
| Input read and scan | O(input bytes) | O(input bytes + S) |
| Uniform stream closed form | O(N) | O(N) |
| Fast 1-ply play | O(S * P * H) | O(max N) |
| Lookahead 2-ply play (`S <= 150,000`) | O(S * K * P * H) | O(max N) |
| Block-buffered output | O(S) | O(256 KiB) |
| Total (large `S`) | O(S * P * H) | O(input bytes + S) |

Because `W`, `H`, `P`, and `K` are fixed constants, total runtime grows linearly with the total piece count `S`. A naive multi-ply grid search without bitmasks and capped lookahead grows exponentially with search depth and stalls on large cases.
