# CODESPTD — Queens on a Board (SPOJ)

https://www.spoj.com/problems/CODESPTD/

## Problem

Given an `N × M` grid of open (`.`) and blocked (`#`) squares, count nonempty sets of queens placed safely on open squares. Two queens attack each other when a straight or diagonal line joins them without crossing a blocked square.

The first input line gives the test case count `T`. Each test case starts with integers `N` and `M`, followed by `N` lines of `M` characters drawn from `.` and `#`.

Print `T` lines, each holding the valid placement count modulo `1000000007`.

The table summarizes the problem bounds and judge limits.

| Parameter | Value |
| --- | --- |
| Test cases (`T`) | `1 <= T <= 100` |
| Rows (`N`) | `1 <= N <= 50` |
| Columns (`M`) | `1 <= M <= 5` |
| Modulus | `1000000007` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The grid stays narrow (`M <= 5`), which keeps the active state space small across rows.

Sample input:

```text
4
3 3
...
...
...
3 3
.#.
.#.
...
2 4
.#..
....
1 1
#
```

Sample output:

```text
17
18
14
0
```

## Idea

Imagine sliding a narrow ruler down the board one row at a time, tracking only the downward shadows that reach the next row. Each column can carry at most three shadow bits (vertical, down-left, and down-right), so the full boundary fits in 13 bits.

This method is row-by-row profile dynamic programming (DP) over active states with a stamp array. A blocked square cuts every shadow that lands on it before the row chooses queens. Trying every subset of open squares directly grows as `2^(N * M)`, whereas the active boundary visits at most 2,089 reachable states.

Track the three shadow bitmasks and walk only active states to count every valid board in milliseconds.

## Why It Works

1. A queen placed on row `r` sends three downward rays into row `r + 1`: straight down, down-left, and down-right.
2. No down-left ray enters column `M - 1`, and no down-right ray enters column `0`.
3. Packing `vert` (5 bits), `downLeft` (4 bits), and `downRight` (4 bits) yields a 13-bit state index (`8192` slots).
4. Clearing shadow bits at blocked columns stops all three rays before the current row checks attacks.
5. Precomputing `rowPlacements[blockMask]` guarantees at most one queen sits in each contiguous open row segment.
6. Subtracting `1` at the end removes the single empty placement where zero queens appear.

The table maps each bitfield in `state` to the column ray it carries into the next row.

| Field | Bits | Shift | Meaning |
| --- | --- | --- | --- |
| `downRight` | `0..3` | `0` | Diagonal ray from `(r - 1, c - 1)` entering column `c` (`c = 1..M - 1`) |
| `downLeft` | `0..3` | `4` | Diagonal ray from `(r - 1, c + 1)` entering column `c` (`c = 0..M - 2`) |
| `vert` | `0..4` | `8` | Vertical ray from `(r - 1, c)` entering column `c` (`c = 0..M - 1`) |
| `attacked` | `0..4` | `0` | Columns hit by `vert or downLeft or (downRight shl 1)` |

Each row advances every incoming ray by one step while dropping rays that leave the board edges.

For the second sample board (`.#.`, `.#.`, `...`), the table traces row-by-row state counts.

| Row | Pattern | Active in | Row placements | Active out | Ways including empty |
| --- | --- | --- | --- | --- | --- |
| `0` | `.#.` | `1` | `4` | `4` | `4` |
| `1` | `.#.` | `4` | `4` | `9` | `9` |
| `2` | `...` | `9` | `4` | `19` | `19` |

Subtracting the empty placement from `19` yields `18`, matching the sample output.

If a board holds only `#`, the empty state `(0, 0, 0)` survives with count `1`. Subtracting `1` wraps cleanly to `0`, and modular addition keeps every intermediate sum below `2 * 1000000007 < 2^31`.

## Code

Precompute valid queen bitmasks for every 5-bit row block pattern once at startup:

```nim
proc initPlacements() =
  for blockMask in 0 ..< rowMaskCount:
    var count = 1
    rowPlacements[blockMask][0] = 0
    var col = 0
    while col < maxCols:
      if ((blockMask shr col) and 1) == 1:
        inc col
        continue
      var segEnd = col
      while segEnd < maxCols and ((blockMask shr segEnd) and 1) == 0:
        inc segEnd
      let baseCount = count
      for pickCol in col ..< segEnd:
        let pickBit = int32(1 shl pickCol)
        for baseIdx in 0 ..< baseCount:
          rowPlacements[blockMask][count] = rowPlacements[blockMask][baseIdx] or pickBit
          inc count
      col = segEnd
    placementCounts[blockMask] = int32(count)
```

- Loop spans all `rowMaskCount = 32` masks and splits each mask into open column runs.
- Each run adds at most one queen bit to every prior subset, avoiding horizontal attacks.
- At most `9` valid placements exist for any 5-cell row pattern.

Read all input into one string buffer and scan integers and board rows by index:

```nim
proc readAllInput(): string =
  var inputData = newStringOfCap(65536)
  var line = ""
  while readLine(stdin, line):
    inputData.add(line)
    inputData.add('\n')
  result = inputData

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = value

proc nextBlockMask(inputData: string, scanPos: var int, colCount: int, allColsMask: int32): int32 =
  var blockMask = int32(rowMaskCount - 1) xor allColsMask
  let totalLen = inputData.len
  var col = 0
  while col < colCount and scanPos < totalLen:
    let ch = inputData[scanPos]
    inc scanPos
    if ch == '#':
      blockMask = blockMask or int32(1 shl col)
      inc col
    elif ch == '.':
      inc col
  result = blockMask
```

- `readAllInput` handles CRLF endings and final lines without a trailing newline.
- `nextInt` skips separators and parses non-negative integers without allocating token strings.
- `nextBlockMask` marks unused columns (`colCount .. 4`) as blocked so one table serves all widths.

Run the active-state DP across rows, clearing blocked rays and shifting diagonals each step:

```nim
proc solveBoard(inputData: string, scanPos: var int, rowCount: int, colCount: int): int32 =
  let allColsMask = int32((1 shl colCount) - 1)
  let diagMask = int32((1 shl (colCount - 1)) - 1)
  var currentBuf = 0
  var activeLen = 1
  activeLists[0][0] = 0
  dpWays[0][0] = 1
  for rowIdx in 0 ..< rowCount:
    let blockMask = nextBlockMask(inputData, scanPos, colCount, allColsMask)
    let freeMask = int32(rowMaskCount - 1) xor blockMask
    let drFreeMask = freeMask shr 1
    let pCount = int(placementCounts[blockMask])
    let nextBuf = 1 - currentBuf
    var nextLen = 0
    inc stampId
    for idx in 0 ..< activeLen:
      let state = activeLists[currentBuf][idx]
      let ways = dpWays[currentBuf][state]
      dpWays[currentBuf][state] = 0
      let downRight = (state and diagMaskLimit) and drFreeMask
      let downLeft = ((state shr diagShift) and diagMaskLimit) and freeMask
      let vert = (state shr vertShift) and freeMask
      let downRightAtCol = downRight shl 1
      let attacked = vert or downLeft or downRightAtCol
      for pIdx in 0 ..< pCount:
        let queenMask = rowPlacements[blockMask][pIdx]
        if (queenMask and attacked) == 0:
          let nextVert = vert or queenMask
          let nextDownLeft = (downLeft or queenMask) shr 1
          let nextDownRight = (downRightAtCol or queenMask) and diagMask
          let nextState = (nextVert shl vertShift) or (nextDownLeft shl diagShift) or nextDownRight
          if seenStamp[nextState] != stampId:
            seenStamp[nextState] = stampId
            activeLists[nextBuf][nextLen] = nextState
            inc nextLen
            dpWays[nextBuf][nextState] = ways
          else:
            var updated = dpWays[nextBuf][nextState] + ways
            if updated >= modValue:
              updated = updated - modValue
            dpWays[nextBuf][nextState] = updated
    currentBuf = nextBuf
    activeLen = nextLen
  var totalWays: int32 = 0
  for idx in 0 ..< activeLen:
    let state = activeLists[currentBuf][idx]
    var updated = totalWays + dpWays[currentBuf][state]
    if updated >= modValue:
      updated = updated - modValue
    totalWays = updated
    dpWays[currentBuf][state] = 0
  if totalWays == 0:
    totalWays = modValue - 1
  else:
    dec totalWays
  result = totalWays
```

- `seenStamp` tracks states visited in the current row without clearing the full 8192-entry array.
- Clearing `dpWays[currentBuf][state]` while iterating prepares the buffer cleanly for reuse.
- `diagMask` strips diagonal bits that exit column `colCount - 1`, preventing dead duplicate states.

Drive all test cases and emit output through a single 256 KiB buffer:

```nim
proc main() =
  initPlacements()
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIdx in 0 ..< testCount:
    let rowCount = nextInt(inputData, scanPos)
    let colCount = nextInt(inputData, scanPos)
    let answer = solveBoard(inputData, scanPos, rowCount, colCount)
    outputBuffer.add($answer)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
```

- Buffering output keeps per-case printing overhead negligible across all `T` cases.
- The final flush guarantees all remaining lines reach standard output before exit.

## Complexity

The table reports time and space cost per phase for `M <= 5` and reachable state count `S`.

| Phase | Time | Space |
| --- | --- | --- |
| Placement table (`initPlacements`) | `O(2^M * M * 2^M)` | `O(2^M * 16)` |
| Input scan (`readAllInput`) | `O(T * N * M)` | `O(T * N * M)` |
| Profile DP per board (`solveBoard`) | `O(N * S * P)` | `O(2^(3M - 2))` |
| Output buffer (`main`) | `O(T)` | `O(256 KiB)` |

Here `S` is at most `665` on an open 5-column board (`2089` globally) and `P <= 9` placements per row.

Total time is `O(T * N * S * P)`, under 6.1 million simple updates at maximum input. Total space is `O(T * N * M + 2^(3M - 2))`. Brute-force backtracking checks up to `2^(N * M)` subsets (`2^250` on an open `50 × 5` board).

Compressing row shadows into 13 bits reduces an exponential board search to a tiny linear sweep.
