# HIPPO — Hippo and Bloody Jungle (SPOJ)

https://www.spoj.com/problems/HIPPO/

## Problem

Three travelers start at cells `A`, `B`, and `C` on a grid containing safe cells `#`, blocked cells `D`, open cells `.`, and tunnel letters `E` through `Z`. Every move costs one unit of time and goes either to any of the eight adjacent passable cells or to any other cell sharing the same tunnel letter. Find the minimum time until all three travelers reach a safe cell, or print `impossible` when any traveler cannot reach one.

Input starts with `T`, the number of test cases. Each case gives height `H` and width `W`, followed by `H` rows of `W` characters. Output one line per case in the form `Case k: time` or `Case k: impossible`.

This table summarizes the problem bounds and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 15` |
| Grid size `H, W` | `1 <= H, W <= 20` |
| Maximum cells | `400` |
| Tunnel letters | `E` through `Z` (`22` types) |
| Time limit | `0.5 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Every case has at most 400 cells, so answers stay under 400 and fit in a 32-bit integer.

Sample input:

```text
2
5 6
C..E#.
.D....
F..E..
.D..A.
.B.D.F
4 4
C.D#
.FDD
A..E
.B.F
```

Sample output:

```text
Case 1: 4
Case 2: impossible
```

## Idea

Running one ripple outward from all safe cells beats running three separate searches from `A`, `B`, and `C`, like measuring water spreading from every exit at once. Because every ordinary step and tunnel jump is reversible and costs 1, the distance from `#` to each friend equals the shortest trip from that friend to `#`. A single breadth-first search (BFS) fills all cell distances in `O(H * W)` time, and each tunnel group expands only once.

Re-scanning a tunnel group on every visit takes `O((H * W)^2)` time when most cells share one letter. Tracking a boolean flag per letter keeps total work linear in the grid size.

## Why It Works

1. Every legal move is undirected and costs 1. An 8-neighbor edge connects two passable cells in both directions, and a tunnel edge connects two equal letters in both directions.
2. All safe cells `#` start in the queue at distance `0`. Because every edge has weight 1, the first time BFS reaches a cell gives its minimum distance to any `#`.
3. When BFS pops the first cell of a tunnel letter `E` through `Z` at distance `d`, every other unvisited cell with that letter lies at distance `d + 1`. Marking `tunnelUsed[tunnelIdx]` stops later pops of the same letter from scanning the group again.
4. A single-occurrence tunnel letter has only itself in its linked list, and its own distance is already non-negative. The loop skips it automatically with no special case.
5. The three travelers move simultaneously and can wait at any safe cell. All three reach safety by the maximum of their three individual distances, or the case is `impossible` if any distance stays `-1` or any starting label is missing.

This table names each term in the state and transition model.

| Term | Role |
| --- | --- |
| `grid[cellIdx]` | Character stored at flat cell index `row * width + col` |
| `dist[cellIdx]` | Minimum moves from any `#`, or `-1` while unvisited |
| `bfsQueue` | Flat FIFO queue holding discovered cell indices |
| `tunnelHead[tunnelIdx]` | Head index of the linked list for tunnel letter `E + tunnelIdx` |
| `tunnelNext[cellIdx]` | Next cell index sharing the same tunnel letter, or `-1` |
| `tunnelUsed[tunnelIdx]` | Flag that ensures each tunnel group expands at most once |
| `friendCell[friendIdx]` | Flat index of `A`, `B`, or `C`, or `-1` if absent |

Storing all tunnel groups inside one `tunnelNext` array avoids dynamic memory and keeps per-case reset constant-sized.

Consider Sample Case 1 (`5 x 6`) with `#` at `(0, 4)`, `A` at `(3, 4)`, `B` at `(4, 1)`, and `C` at `(0, 0)`. This table shows the BFS distance computed for every cell (`D` marks blocked cells).

| Row \ Col | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 4 | 3 | 2 | 1 | 0 | 1 |
| 1 | 4 | D | 2 | 1 | 1 | 1 |
| 2 | 4 | 3 | 2 | 2 | 2 | 2 |
| 3 | 4 | D | 3 | 3 | 3 | 3 |
| 4 | 5 | 4 | 4 | D | 4 | 4 |

Tunnel `E` connects `(0, 3)` at distance `1` to `(2, 3)` at distance `2`, which lets `B` reach `(4, 1)` at distance `4`. The distances for `A`, `B`, and `C` are `3`, `4`, and `4`, so the answer is `max(3, 4, 4) = 4`.

## Code

Bulk buffered input reads stdin in large blocks and scans integers and grid symbols without allocating strings.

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

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (int(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true

proc readNextCell(cell: var char): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      cell = ch
      return true
```

Skipping all bytes `<= ' '` handles blank lines, tabs, leading or trailing spaces, and `CRLF` endings cleanly. Reading non-negative integers with `int(ch) - firstDigitCode` runs in linear time with zero heap allocations.

Buffered output collects formatted lines in a fixed 256 KiB array and flushes when nearly full or at program exit.

```nim
proc writeCaseLine(caseIndex: int, answer: int) =
  writeText("Case ")
  writeNonNegInt(caseIndex)
  writeText(": ")
  if answer < 0:
    writeText("impossible\n")
  else:
    writeNonNegInt(answer)
    writeText("\n")
```

Formatting digits into a 16-byte stack array avoids temporary string allocations. One final `flushOutput()` call after the loop guarantees all trailing bytes reach stdout.

`solveCase` reads one grid, seeds the queue from every `#`, builds tunnel linked lists, and runs the multi-source BFS.

```nim
  for cellIdx in 0 ..< totalCells:
    var cellChar = '.'
    if not readNextCell(cellChar):
      return -1
    grid[cellIdx] = cellChar
    dist[cellIdx] = -1
    tunnelNext[cellIdx] = -1
    if cellChar == '#':
      dist[cellIdx] = 0
      bfsQueue[queueTail] = int32(cellIdx)
      inc queueTail
    elif cellChar >= 'A' and cellChar <= 'C':
      let friendIdx = int(cellChar) - firstFriendCode
      friendCell[friendIdx] = int32(cellIdx)
    elif cellChar >= 'E' and cellChar <= 'Z':
      let tunnelIdx = int(cellChar) - firstTunnelCode
      tunnelNext[cellIdx] = tunnelHead[tunnelIdx]
      tunnelHead[tunnelIdx] = int32(cellIdx)
```

Looping `cellIdx` from `0` to `totalCells - 1` maps row `r` and column `c` to `r * width + c`. Prepending each tunnel cell to `tunnelHead[tunnelIdx]` builds all 22 groups in `O(H * W)` total time.

The BFS loop visits all eight neighbors and expands each tunnel letter at most once.

```nim
  while queueHead < queueTail:
    let curIdx = int(bfsQueue[queueHead])
    inc queueHead
    let nextDist = dist[curIdx] + 1
    let curRow = curIdx div width
    let curCol = curIdx - curRow * width
    for dirIdx in 0 ..< dirCount:
      let nextRow = curRow + rowDelta[dirIdx]
      let nextCol = curCol + colDelta[dirIdx]
      if nextRow >= 0 and nextRow < height and nextCol >= 0 and nextCol < width:
        let neighborIdx = nextRow * width + nextCol
        if grid[neighborIdx] != 'D' and dist[neighborIdx] < 0:
          dist[neighborIdx] = nextDist
          bfsQueue[queueTail] = int32(neighborIdx)
          inc queueTail
    let curChar = grid[curIdx]
    if curChar >= 'E' and curChar <= 'Z':
      let tunnelIdx = int(curChar) - firstTunnelCode
      if not tunnelUsed[tunnelIdx]:
        tunnelUsed[tunnelIdx] = true
        var peerIdx = int(tunnelHead[tunnelIdx])
        while peerIdx >= 0:
          if dist[peerIdx] < 0:
            dist[peerIdx] = nextDist
            bfsQueue[queueTail] = int32(peerIdx)
            inc queueTail
          peerIdx = int(tunnelNext[peerIdx])
```

Checking `grid[neighborIdx] != 'D' and dist[neighborIdx] < 0` guarantees each cell enters `bfsQueue` at most once. Checking `not tunnelUsed[tunnelIdx]` ensures each tunnel linked list is traversed at most once, even when 396 cells share the same letter.

After BFS ends, one 3-step loop takes the maximum distance across `A`, `B`, and `C`.

```nim
  var maxDist = 0
  for friendIdx in 0 ..< friendCount:
    let startIdx = int(friendCell[friendIdx])
    if startIdx < 0:
      return -1
    let reachDist = int(dist[startIdx])
    if reachDist < 0:
      return -1
    if reachDist > maxDist:
      maxDist = reachDist
  return maxDist
```

Returning `-1` whenever any `startIdx` or `reachDist` is negative handles disconnected grids, missing `#` cells, and incomplete inputs cleanly.

## Complexity

Every cell enters the queue at most once, checks 8 neighbors, and joins one tunnel list traversed at most once.

This table lists time and space per phase for one test case with `N = H * W` cells.

| Phase | Time | Space |
| --- | --- | --- |
| Read grid and link tunnels | `O(N)` | `O(N)` |
| Multi-source BFS (8-dir + tunnels) | `O(N)` | `O(N)` |
| Read friend distances | `O(1)` | `O(1)` |
| Total per case | `O(N)` | `O(N)` |
| Total over `T` cases | `O(T * H * W)` | `O(H * W)` plus fixed I/O buffers |

Running three separate searches without marking expanded tunnel groups costs `O(T * (H * W)^2)` in the worst case. Reverse multi-source BFS with one-shot tunnel expansion reduces the entire run to linear time in the input size.
