# CROSSES — The Game of Crosses & Crosses (SPOJ)

https://www.spoj.com/problems/CROSSES/

## Problem

Red and black take turns placing crosses on empty squares of an `n x n` board, with red moving first. After each move, every full rectangle with sides at least 2 is cut off at once.

When no empty squares remain, each player scores their surviving crosses. Given red's moves and the final score `(sr, sb)`, reconstruct a valid move order for black.

Each input begins with `t` (`t = 100`). Each test case gives `n`, `sr`, and `sb`, followed by `ceil(n^2 / 2)` pairs `(xi, yi)` for red's turns. For each case `i`, print `case i Y` followed by `floor(n^2 / 2)` coordinate pairs for black, or `case i N` if no sequence matches.

This table lists the stated limits for the problem.

| Item | Value |
| --- | --- |
| Test cases `t` | `100` (`1` in sample) |
| Board side `n` | `3 <= n <= 250` |
| Scores | `0 <= sb < sr` |
| Coordinates | `1 <= xi, yi <= n` |
| Time limit | `17 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample input and one valid output are shown verbatim below.

```text
1
3 2 1
1 1
2 3
2 2
3 3
1 2
```

```text
case 1 Y
3 1
1 3
2 1
3 2
```

## Idea

Treating black's schedule as a domino chain of `2 x 2` blocks turns each swap into a tiny local repair.

Red's squares and turns are fixed, so black's job is picking a permutation (ordering) of the remaining cells. Each swap affects only a few nearby `2 x 2` blocks.

A min-heap (smallest-first queue) repairs the removal times in place. For `n <= 4`, exact backtracking checks every permutation.

On larger boards, the solver picks the closest starting order among several simple patterns and runs local swap search until the score error reaches zero. A full turn-by-turn replay verifies every claimed solution before printing `Y`.

## Why It Works

Four facts prove that local repair matches the full game rules.

1. Every full rectangle with sides at least 2 is a union of full `2 x 2` blocks. Cutting all full `2 x 2` blocks at once removes the exact same squares as cutting all larger rectangles.
2. Only occupied squares are removed. An unplaced square never disappears, so every permutation of black's cells is a legal game.
3. A `2 x 2` block `Q` finishes at time `T(Q) = max(turn)` of its four cells. It fires if and only if all four cells still have removal time at least `T(Q)`.
4. A cell's removal time `rem[v]` is the smallest firing time among all `2 x 2` blocks that contain `v`, or infinity if `v` survives. Dependencies go strictly forward in turn order, so processing dirty blocks by increasing `T(Q)` yields the unique fixed point.

The formulas below summarize the dynamic state for each cell `v` and `2 x 2` block `Q`.

| Term | Meaning |
| --- | --- |
| `cellTurn[v]` | Fixed odd turn for red, chosen even turn for black |
| `blockTime[Q]` | Maximum `cellTurn` among the four cells of `Q` |
| `remTurn[v]` | Earliest turn that removes `v`, or `InfTurn` if `v` stays |
| `blockFires[Q]` | True when every corner of `Q` has `remTurn >= blockTime[Q]` |
| `error` | `abs(curAlive[1] - targetRed) + abs(curAlive[2] - targetBlack)` |

Each entry directly determines whether a block triggers or stays silent after a swap.

On the `3 x 3` sample with target `(2, 1)`, red plays `(1,1)`, `(2,3)`, `(2,2)`, `(3,3)`, `(1,2)` at turns `1, 3, 5, 7, 9`. Black plays `(3,1)`, `(1,3)`, `(2,1)`, `(3,2)` at turns `2, 4, 6, 8`.

- At turns `1..7`, no `2 x 2` block is complete, so all seven crosses stay on the board.
- At turn `8`, black places `(3,2)`. Blocks `(2..3, 1..2)` and `(2..3, 2..3)` both complete at turn `8`.
- Both blocks fire at once, removing all six cells in rows 2 and 3. Only `(1,1)=R` and `(1,3)=B` remain.
- At turn `9`, red places `(1,2)`. No `2 x 2` block remains, so the game ends at `2:1`.

On `n <= 4`, the pruning rule checks `alive + remainingMoves >= target` for both colors. Because removed squares never return, any branch failing that bound cannot match the target.

## Code

Input reading pulls all bytes into one string once, and output appends preformatted coordinates into a `256 KiB` buffer.

Read all input bytes and scan signed integers without token splitting:

```nim
proc readAllInput() =
  inputData = newStringOfCap(1 shl 20)
  while true:
    let bytesRead = stdin.readBuffer(addr readChunk[0], ReadChunkBytes)
    if bytesRead <= 0:
      break
    let prevLen = inputData.len
    inputData.setLen(prevLen + bytesRead)
    copyMem(addr inputData[prevLen], addr readChunk[0], bytesRead)
  inputLen = inputData.len
  scanPos = 0

proc nextInt(): int =
  while scanPos < inputLen and inputData[scanPos] <= ' ':
    scanPos += 1
  var sign = 1
  if scanPos < inputLen and inputData[scanPos] == '-':
    sign = -1
    scanPos += 1
  var value = 0
  while scanPos < inputLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    value = value * 10 + (int(ch) - 48)
    scanPos += 1
  return value * sign
```

The scanner skips blank lines, tabs, and `CRLF` endings cleanly. It costs `O(inputBytes)` total with zero per-token allocations.

Swap two black turns and repair only affected `2 x 2` blocks:

```nim
proc swapBlack(idxFirst: int, idxSecond: int) =
  let posFirst = int(blackMoves[idxFirst])
  let posSecond = int(blackMoves[idxSecond])
  blackMoves[idxFirst] = int32(posSecond)
  blackMoves[idxSecond] = int32(posFirst)
  let turnFirst = cellTurn[posFirst]
  let turnSecond = cellTurn[posSecond]
  cellTurn[posFirst] = turnSecond
  cellTurn[posSecond] = turnFirst
  let step = stride
  var touched: array[8, int]
  var touchLen = 0
  let candFirst = [posFirst - step - 1, posFirst - step, posFirst - 1, posFirst]
  for blockPos in candFirst:
    if validBlock[blockPos]:
      touched[touchLen] = blockPos
      touchLen += 1
  let candSecond = [posSecond - step - 1, posSecond - step, posSecond - 1, posSecond]
  for blockPos in candSecond:
    if validBlock[blockPos]:
      var duplicate = false
      for j in 0 ..< touchLen:
        if touched[j] == blockPos:
          duplicate = true
          break
      if not duplicate:
        touched[touchLen] = blockPos
        touchLen += 1
  resetStamp()
  heapLen = 0
  heapOverflow = false
  for i in 0 ..< touchLen:
    let blockPos = touched[i]
    let oldTime = blockTime[blockPos]
    let newTime = calcBlockTime(blockPos)
    if newTime != oldTime:
      if blockFires[blockPos]:
        unkillBlock(blockPos, oldTime)
      blockTime[blockPos] = newTime
      heapPush(blockPos, newTime)
  while heapLen > 0 and not heapOverflow:
    var blockPos = 0
    var triggerTime: int32 = 0
    heapPop(blockPos, triggerTime)
    if triggerTime != blockTime[blockPos]:
      continue
    let shouldFire = remTurn[blockPos] >= triggerTime and
                     remTurn[blockPos + 1] >= triggerTime and
                     remTurn[blockPos + step] >= triggerTime and
                     remTurn[blockPos + step + 1] >= triggerTime
    if shouldFire and not blockFires[blockPos]:
      killBlock(blockPos, triggerTime)
    elif not shouldFire and blockFires[blockPos]:
      unkillBlock(blockPos, triggerTime)
  if heapOverflow:
    buildInitial()
```

At most eight `2 x 2` blocks touch the swapped cells. Generation stamps prevent duplicate `(blockPos, triggerTime)` entries from filling the heap.

Run an independent turn-by-turn replay to verify every candidate answer:

```nim
proc simulateFull(outRed: var int, outBlack: var int) =
  let totalGrid = stride * stride
  for i in 0 ..< totalGrid:
    simGrid[i] = 0'u8
  var counts: array[3, int]
  for turnIdx in 0 ..< redCount:
    applySimMove(int(redMoves[turnIdx]), 1'u8, counts)
    if turnIdx < blackCount:
      applySimMove(int(blackMoves[turnIdx]), 2'u8, counts)
  outRed = counts[1]
  outBlack = counts[2]
```

This loop costs `O(n^2)` and runs only when the incremental score error reaches zero. It guards against any drift before printing `case i Y`.

## Complexity

Let `N = n^2` be the number of squares on a board and `S` be the total swap budget across all cases.

This table splits the time and memory cost by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read input and parse integers | `O(t * N)` | `O(inputBytes)` |
| Initial build and candidate orders | `O(N log N)` per order | `O(N)` |
| Exact search (`n <= 4`) | `O((floor(N / 2))!)` with pruning | `O(1)` |
| Local swap repair (`n >= 5`) | `O(k log k)` per swap, `k` affected blocks | `O(N)` |
| Final replay and buffered write | `O(t * N)` | `O(256 KiB)` |
| Total | `O(t * N log N + S * k_avg log k_avg)` | `O(inputBytes + N)` |

A naive solver replays all `n^2` turns on every candidate swap, which multiplies the search cost by `N`. Incremental block repair touches only the local cascade around the two swapped squares and keeps memory flat across cases.
