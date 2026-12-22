# GNYR04I — Histology Assistant (SPOJ)

https://www.spoj.com/problems/GNYR04I/

## Problem

You receive black-and-white bitmaps of stained (marked `X`) and unstained (marked `.`) pixels. For each 4-connected region whose pixel count meets a minimum threshold, output its clockwise outer boundary as compass move codes.

Each instance starts with three integers: row count, column count, and minimum pixel count. Next come the bitmap rows of `.` and `X` characters. Input ends at a row count of `0`.

For each instance, print the number of kept regions on one line. List regions in row-major order by their topmost, leftmost pixel. For each kept region, print `row col moveCount` (1-indexed), then the move sequence wrapped at 40 characters per line.

Move codes follow the eight clockwise compass directions:

```text
H  A  B
G     C
F  E  D
```

These bounds and judge limits apply to every instance.

| Item | Value |
|---|---|
| Rows | At most 47 |
| Columns | At most 63 |
| Minimum region size | At least 2 |
| Time limit | 0.100 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

A grid of at most 47 by 63 cells holds at most 2,961 pixels per instance.

Sample input:

```text
20 40 4
........................................
.XX.....................................
..X.................XXX......XXX........
.....................XXX....XXX.........
.......XXX............XXX..XXX..........
.....XXXXXXX...........XXXXXX...........
....XXXXXXXXX...........XXXX............
...XXXX...XXXX...........XX.............
..XXX.......XXX.........................
..XXX.......XXX........XXXXXXX..........
.XXX.........XXX.......XXXXXXX..........
.XXX.........XXX.......XXXXXXX..........
.XXX.........XXX.......XXXXXXX..........
..XXX.......XXX...........X.............
..XXX.......XXX...........X.............
...XXXX...XXXX.........XXXXXXX..........
....XXXXXXXXX..........XXXXXXX..........
.....XXXXXXX...........XXXXXXX..........
.......XXX.............XXXXXXX..........
........................................
12 40 4
.X.X.X.X.X.X......XX...XXXXXXXXXXXXXXXX.
.XXX.XXX.XXX......XX..XXXXXXXXXXXXXXXXXX
.X...X...X........XX..XX.............XXX
.X.X.X.X.X.X......XX..XX...XXXXXXXX...XX
.XXX.XXX.XXX......XX..XX..XXXXXXXXXX..XX
.X...X...X........XX..XX..XX......XX..XX
.X.X.X.X.X.X......XX..XXX........XXX..XX
.XXX.XXX.XXX......XX..XXXXXXXXXXXXXX..XX
.X...X...X........XX...XXXXXXXXXXXX...XX
.X.X.X.X.X.X......XXX................XXX
.XXXXXXXXXXX......XXXXXXXXXXXXXXXXXXXXXX
...................XXXXXXXXXXXXXXXXXXXX.
0 0 0
```

Sample output:

```text
3
3 21 22
CCDDDCBBBCCFFFFFGHHHHH
5 8 36
CCDCDDDEDEEFEFFFGFGGHGHHHAHAABABBBCB
10 24 38
CCCCCCEEEGGFEDCCEEEGGGGGGAAACCBAHGGAAA
2
1 2 103
DBEGFEDBEGFEDBEGFEDBDBAAAAAAAAADBEGFEDBE
GFEDBEGFEDBDBAAAAAAAAADBEGFEDBEGFEDBEGFE
DBEGGGGGGGGGGAAAAAAAAAA
1 19 159
CEEEEEEEEDDCCCCCCCCCCCCCCCBBAAAAAHHGGGGG
GGGGGGGFEEEDDCCCCCCCBBHGGGGGFGABCCCCCCCD
EEEFGGGGGGGGGGGHAAAAAABCCCCCCCCCCCCCCCDE
EEEEEEEEFGGGGGGGGGGGGGGGGGGGHAAAAAAAAAA
```

## Idea

Walk around each stained region like following a hedge maze with your left hand on the outer wall. First label every 4-connected region with breadth-first search (BFS, expanding one layer at a time). For each region that reaches the minimum size, trace its outer boundary by turning left 90 degrees after each move and picking the first clockwise neighbor with the same label.

The label check keeps diagonally touching regions separate without sorting or merging contours. Each cell and each outer step runs in constant work, so one instance costs linear time in its area. Checking all pixels against every boundary candidate from scratch would repeat work across neighboring cells and lose clarity.

One BFS pass plus one wall-following pass solves each bitmap in linear time.

## Why It Works

1. Row-major scanning visits the topmost, leftmost pixel of every unvisited region first.
2. Assigning a unique `compId` to each 4-connected region prevents the 8-direction tracer from jumping diagonally into a neighboring region.
3. Padding `compGrid` with a one-cell ring of `0` values turns every out-of-bounds neighbor into an unstained pixel with zero bounds checks.
4. Entering `startCell` from the left sets `prevDir = 2` (east). Rotating left by 90 degrees gives `(prevDir + 6) and 7` (north), which always points into empty space outside the region.
5. Stopping only when the tracer repeats the first transition `(startCell, firstNext)` closes loops cleanly even if a region touches its start pixel more than once.
6. Every component has at least 2 pixels, so at most `(47 * 63) div 2 = 1480` components exist per instance.

Each term in the wall-following step plays one exact role.

| Expression | Role |
|---|---|
| `compGrid[neighborCell] == compId` | Keeps moves inside the current 4-connected region |
| `prevDir = 2` | Models entering `startCell` from the unstained cell to its left |
| `(prevDir + 6) and 7` | Turns 90 degrees counterclockwise to start scanning outside the wall |
| `(scanStart + offset) and 7` | Checks the eight neighbors clockwise (`offset` from 0 to 7) |
| `curCell == startCell and nextCell == firstNext` | Ends the trace on the exact closing transition |

Those five rules guarantee that the tracer hugs the outer boundary clockwise and ignores interior holes.

Consider this 3-by-4 bitmap with minimum size 2:

```text
.X.X
.XXX
XX..
```

Region 1 starts at `(1, 2)` and contains 6 pixels. The table traces every move around its outer wall.

| Step | Current | `prevDir` | `scanStart` | Move | Next |
|---|---|---|---|---|---|
| 1 | (1, 2) | C | A | D | (2, 3) |
| 2 | (2, 3) | D | B | B | (1, 4) |
| 3 | (1, 4) | B | H | E | (2, 4) |
| 4 | (2, 4) | E | C | G | (2, 3) |
| 5 | (2, 3) | G | E | F | (3, 2) |
| 6 | (3, 2) | F | D | G | (3, 1) |
| 7 | (3, 1) | G | E | B | (2, 2) |
| 8 | (2, 2) | B | H | A | (1, 2) |

At step 9 from `(1, 2)`, the first clockwise neighbor is again `(2, 3)` (`firstNext`), so tracing stops and emits:

```text
1
1 2 8
DBEGFGBA
```

Note that pixel `(2, 3)` appears twice in the walk, so `moveCount` is 8 even though fewer distinct pixels sit on the border.

## Code

Bulk input and output keep per-byte overhead negligible across many instances.

```nim
proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch >= '0' and ch <= '9':
      break
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true

proc readNextPixel(): char =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return '.'
    if ch == '.' or ch == 'X' or ch == 'x':
      return ch
```

Role: scan integers and bitmap characters from the fixed `inputBuf`.
Skipping non-digits handles blank lines, tabs, commas, BOM bytes, and CRLF endings.
Each byte is visited once in `O(input bytes)` total time.

```nim
proc traceBoundary(startCell: int; compId: int; writeOffset: int): int =
  var curCell = startCell
  var prevDir = 2
  var firstNext = -1
  var stepCount = 0
  while true:
    let scanStart = (prevDir + 6) and 7
    var chosenDir = 0
    var nextCell = 0
    for offset in 0 .. 7:
      let candidateDir = (scanStart + offset) and 7
      let neighborCell = curCell + compassOffsets[candidateDir]
      if compGrid[neighborCell] == compId:
        chosenDir = candidateDir
        nextCell = neighborCell
        break
    if stepCount == 0:
      firstNext = nextCell
    elif curCell == startCell and nextCell == firstNext:
      break
    moveLog[writeOffset + stepCount] = directionCodes[chosenDir]
    inc stepCount
    curCell = nextCell
    prevDir = chosenDir
  result = stepCount
```

Role: trace one region's clockwise outer boundary into `moveLog`.
The inner loop checks at most 8 neighbors per step (`offset` in `0 .. 7`).
Checking `compGrid[neighborCell] == compId` avoids hopping across diagonal neighbors from another region.
Total work is `O(moveCount)` for the region.

```nim
  var nextCompId = 1
  var keptCount = 0
  var totalMoves = 0
  for row in 1 .. rowCount:
    let rowBase = row * stride
    for col in 1 .. colCount:
      let startCell = rowBase + col
      if compGrid[startCell] != -1:
        continue
      let compId = nextCompId
      inc nextCompId
      compGrid[startCell] = compId
      bfsQueue[0] = startCell
      var head = 0
      var tail = 1
      while head < tail:
        let curCell = bfsQueue[head]
        inc head
        for dirIdx in 0 .. 3:
          let neighborCell = curCell + cardinalOffsets[dirIdx]
          if compGrid[neighborCell] == -1:
            compGrid[neighborCell] = compId
            bfsQueue[tail] = neighborCell
            inc tail
      if tail >= minPixels:
        let stepCount = traceBoundary(startCell, compId, totalMoves)
        compStartRow[keptCount] = row
        compStartCol[keptCount] = col
        compMoveOffset[keptCount] = totalMoves
        compMoveCount[keptCount] = stepCount
        totalMoves = totalMoves + stepCount
        inc keptCount
```

Role: discover 4-connected regions in row-major order and trace each one meeting `minPixels`.
Iterative BFS over `bfsQueue` visits every stained cell once and avoids recursion depth limits.
Storing each kept region's slice in `moveLog` lets the program print `keptCount` before any contour line.
The loop runs in `O(rowCount * colCount)` time per instance.

```nim
  var idx = 0
  while idx < moveCount:
    if outputPos + flushMargin > outputBufSize:
      flushOutput()
    var chunkEnd = idx + wrapWidth
    if chunkEnd > moveCount:
      chunkEnd = moveCount
    while idx < chunkEnd:
      outputBuf[outputPos] = moveLog[moveOffset + idx]
      inc outputPos
      inc idx
    outputBuf[outputPos] = '\n'
    inc outputPos
```

Role: wrap a component's move string at 40 characters per line into `outputBuf`.
Flushing whenever `outputPos + flushMargin > outputBufSize` caps memory at 256 KiB.
Stopping the outer loop at `idx < moveCount` prevents an extra blank line when `moveCount` is a multiple of 40.
This phase writes each output byte once in `O(moveCount)` time.

## Complexity

Let `R` be `rowCount`, `C` be `colCount`, and `M` be the sum of boundary move lengths in one instance.

| Phase | Time | Space |
|---|---|---|
| Read and pad grid | O(R * C) | O(R * C) |
| 4-connected BFS labeling | O(R * C) | O(R * C) |
| Clockwise boundary trace | O(M) | O(M) |
| Buffered 40-char output | O(M) | O(1) extra (fixed 256 KiB buffer) |
| Total per instance | O(R * C) | O(R * C) |

Because `M` is bounded by `O(R * C)`, each instance takes linear time and linear memory in the grid area. Searching the whole grid from scratch per boundary step would take quadratic time in the area instead of linear time.

Total time and memory stay linear in the number of pixels across every instance.
