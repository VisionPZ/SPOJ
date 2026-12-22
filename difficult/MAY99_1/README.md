# MAY99_1 — Tom and Jerry (SPOJ)

https://www.spoj.com/problems/MAY99_1/

## Problem

Tom chases Jerry on an `m` by `n` grid of open cells and walls. Both players know Jerry's full path and move up, down, left, right, or wait each turn.

Jerry escapes by reaching any open border cell other than his starting cell before Tom reaches it. Jerry cannot return along a move in reverse (`B` back to `A`), and sharing a cell with Tom counts as capture.

Print `J D` with the smallest escape time `D` if Jerry can escape. Otherwise print `T D` with the largest time `D` Jerry stays alive before capture.

The input gives one grid per file.

| Item | Value |
|---|---|
| Grid size | `1 <= m, n <= 100` |
| Cell symbols | `.` open, `#` wall, `T` Tom, `J` Jerry |
| Escape cells | Open border cells excluding Jerry's start |
| Time limit | `0.100s` |
| Memory limit | `1536MB` |
| Source limit | `50000B` |

The table lists the bounds and judge limits for the single test case in each file.

Sample input 1:

```
4 4
#..J
#...
#.T.
####
```

Sample output 1:

```
J 1
```

Sample input 2:

```
6 3
###
#J#
#.T
###
###
#.#
```

Sample output 2:

```
T 2
```

## Idea

Treat Tom's shortest distance to every cell as a closing timer, like rising water that seals each room on a fixed turn. Jerry enters a cell safely only if he arrives strictly before that timer hits zero.

Run two Breadth-First Searches (BFS, layer-by-layer grid scans) to fill `tomDist` from Tom and `jerryDist` from Jerry. Call a cell safe when `jerryDist[cellIdx] < tomDist[cellIdx]`.

The smallest `jerryDist` on a safe non-start border cell gives the escape time `D`. If none exists, the largest `tomDist` among all safe cells gives the survival time `D`.

Simulating every move and wait at every turn costs far more work and tracks redundant states. Two flat BFS passes finish the chase in linear time.

## Why It Works

1. Tom can wait at any cell, so Tom can catch Jerry at cell `u` on every turn `t >= tomDist[u]`.
2. Any safe cell arrival obeys `t < tomDist[u]`, which also blocks head-on swaps across an edge.
3. If `jerryDist[u] < tomDist[u]`, every cell on a shortest path from Jerry to `u` is strictly safe by the triangle inequality.
4. A shortest path visits no cell twice, so it never reverses a previous move from `B` back to `A`.
5. Waiting never helps Jerry escape, because delaying an arrival can only hit Tom's timer sooner.
6. When no safe border cell exists, Jerry survives longest by walking a shortest path to the safe cell with maximum `tomDist` and waiting there.

Each term in the table maps a grid quantity to its role in the answer.

| Term | Meaning |
|---|---|
| `tomDist[u]` | Earliest turn Tom can reach cell `u` |
| `jerryDist[u]` | Earliest turn Jerry can reach cell `u` |
| Safe cell | Any open cell with `jerryDist[u] < tomDist[u]` |
| Exit cell | Border cell other than `jerryStart` |
| `bestEscape` | Minimum `jerryDist[u]` over safe exit cells |
| `bestSurvive` | Maximum `tomDist[u]` over all safe cells |

Every decision compares those two distances once per open cell.

Worked example on sample 2 (`6 x 3`):

```
###
#J#
#.T
###
###
#.#
```

The table lists every open cell reachable from Jerry in sample 2.

| Cell `(row, col)` | `jerryDist` | `tomDist` | Safe (`jerryDist < tomDist`) | Exit |
|---|---|---|---|---|
| `(1, 1)` | `0` | `2` | Yes | No |
| `(2, 1)` | `1` | `1` | No | No |
| `(2, 2)` | `2` | `0` | No | Yes |

Only `(1, 1)` is safe and it is not an exit, so `bestSurvive = tomDist[(1, 1)] = 2` and the answer is `T 2`.

## Code

Source: [solution.nim](solution.nim).

Buffered input reader:

```nim
proc loadAllInput() =
  while true:
    if inputLength + readChunkBytes > inputBuffer.len:
      inputBuffer.setLen(inputBuffer.len * 2)
    let gotBytes = readBuffer(stdin, addr inputBuffer[inputLength], readChunkBytes)
    if gotBytes <= 0:
      break
    inputLength = inputLength + gotBytes
  inputBuffer.setLen(inputLength)
```

This loop reads all of stdin into one flat string buffer using fixed chunks (`readChunkBytes = 65536`). It avoids per-line syscalls and resizes only when needed, costing `O(input bytes)`.

Hand scanner for integers and grid cells:

```nim
proc readNextInt(): int =
  while scanPos < inputLength and ord(inputBuffer[scanPos]) <= 32:
    scanPos = scanPos + 1
  var value = 0
  while scanPos < inputLength:
    let chCode = ord(inputBuffer[scanPos])
    if chCode < firstDigitValue or chCode > 57:
      break
    value = value * 10 + (chCode - firstDigitValue)
    scanPos = scanPos + 1
  return value

proc readNextCell(): char =
  while scanPos < inputLength:
    let ch = inputBuffer[scanPos]
    scanPos = scanPos + 1
    if ch == '.' or ch == '#' or ch == 'T' or ch == 'J':
      return ch
  return '#'
```

`readNextInt` parses non-negative dimensions without allocating token strings, and `readNextCell` skips spaces, tabs, blank lines, and carriage returns. `scanPos` walks forward once, costing `O(input bytes)`.

Padded flat-array BFS:

```nim
proc runBfs(startIdx: int, rowStride: int, totalCells: int, infDist: int32, distArr: var seq[int32]) =
  for i in 0 ..< totalCells:
    distArr[i] = infDist
  var headIdx = 0
  var tailIdx = 0
  distArr[startIdx] = 0
  queueData[tailIdx] = int32(startIdx)
  tailIdx = tailIdx + 1
  while headIdx < tailIdx:
    let currIdx = int(queueData[headIdx])
    headIdx = headIdx + 1
    let nextDist = distArr[currIdx] + 1
    let upIdx = currIdx - rowStride
    if cellGrid[upIdx] != 0 and distArr[upIdx] == infDist:
      distArr[upIdx] = nextDist
      queueData[tailIdx] = int32(upIdx)
      tailIdx = tailIdx + 1
    let downIdx = currIdx + rowStride
    if cellGrid[downIdx] != 0 and distArr[downIdx] == infDist:
      distArr[downIdx] = nextDist
      queueData[tailIdx] = int32(downIdx)
      tailIdx = tailIdx + 1
    let leftIdx = currIdx - 1
    if cellGrid[leftIdx] != 0 and distArr[leftIdx] == infDist:
      distArr[leftIdx] = nextDist
      queueData[tailIdx] = int32(leftIdx)
      tailIdx = tailIdx + 1
    let rightIdx = currIdx + 1
    if cellGrid[rightIdx] != 0 and distArr[rightIdx] == infDist:
      distArr[rightIdx] = nextDist
      queueData[tailIdx] = int32(rightIdx)
      tailIdx = tailIdx + 1
```

A one-cell ring of walls (`0`) surrounds the real grid inside `cellGrid`, so `rowStride = colCount + 2`. Every neighbor offset stays in bounds without row or column checks, costing `O(m * n)` time.

Safe-cell scan and output formatting:

```nim
  for rowIdx in 0 ..< rowCount:
    let rowOffset = (rowIdx + 1) * rowStride
    let onRowEdge = (rowIdx == 0) or (rowIdx == rowCount - 1)
    for colIdx in 0 ..< colCount:
      let cellIdx = rowOffset + colIdx + 1
      if cellGrid[cellIdx] == 0:
        continue
      let jerryTime = jerryDist[cellIdx]
      let tomTime = tomDist[cellIdx]
      if jerryTime < tomTime:
        if tomTime > bestSurvive:
          bestSurvive = tomTime
        if (onRowEdge or colIdx == 0 or colIdx == colCount - 1) and cellIdx != jerryStart:
          if jerryTime < bestEscape:
            bestEscape = jerryTime
  if bestEscape < infDist:
    outputBuffer.add("J ")
    outputBuffer.add($bestEscape)
    outputBuffer.add('\n')
  else:
    outputBuffer.add("T ")
    outputBuffer.add($bestSurvive)
    outputBuffer.add('\n')
  flushOutput(true)
```

This loop checks `cellIdx != jerryStart` so Jerry never exits from his starting border cell, and appends the single answer line to `outputBuffer` before flushing once. It runs in `O(m * n)` time.

## Complexity

The table summarizes time and space by phase for an `m` by `n` grid.

| Phase | Time | Space |
|---|---|---|
| Bulk input and parse | `O(input bytes)` | `O(m * n)` |
| Tom BFS (`tomDist`) | `O(m * n)` | `O(m * n)` |
| Jerry BFS (`jerryDist`) | `O(m * n)` | `O(m * n)` |
| Safe-cell scan and output | `O(m * n)` | `O(1)` extra |
| Total | `O(m * n)` | `O(m * n)` |

With `m, n <= 100`, the padded grid holds at most `102 * 102 = 10404` cells. Exploring all simple paths from Jerry would blow up exponentially, whereas two flat BFS passes finish in linear time.
