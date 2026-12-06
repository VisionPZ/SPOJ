# SEGFAULT — Segfault (SPOJ)

<https://www.spoj.com/problems/SEGFAULT/>

## Problem

Petar launches any number of programs from one start cell in a character grid. Each program steps to a neighboring cell and captures free cells. Nikolaj launches straight-line programs that capture cells along a fixed direction and terminate with a segfault on obstacles or Petar's cells. A tie over a free cell goes to Nikolaj. Find how many cells Petar can capture with the best plan.

The input gives `rowCount` and `columnCount`, then one string per row using `.`, `#`, and `S`. Next comes `programCount`, then one `X Y DIR` line per program with one-based coordinates. Print a single integer.

| item | bound |
|---|---|
| `rowCount`, `columnCount` | 1 to 1000 |
| `programCount` | 1 to 500000 |
| direction | `U`, `D`, `L`, `R` |
| judge limit | 300 ms, 1536 MB |

The product of rows and columns and the program count both drive the design, so the simulation must process each cell-direction pair at most once.

Sample input:

```
6 5
#.S.#
.....
.....
...##
##...
...##
2
2 1 R
3 5 L
```

Sample output:

```
18
```

## Idea

Simulate both players in lockstep, one time step at a time, like two spreading waves where Nikolaj moves first each turn. Because Petar has infinitely many cores, expanding greedily from `S` one BFS layer per step is always optimal: capturing cells as early as possible maximizes both reach and blocking power. Whenever a Nikolaj program hits `#` or a cell already owned by Petar, it segfaults and stops, so cells further down its ray remain free even if Petar needs a long detour to reach them. Tracking `visitedDir` per cell ensures that at most one Nikolaj ray per direction ever traverses a given cell, keeping the total work linear in the grid size.

## Why It Works

1. At time zero, Petar owns `S`. On each subsequent step, Nikolaj's active frontier moves first so ties on free cells go to Nikolaj.
2. A Nikolaj program hitting `#` or a Petar-owned cell terminates immediately and never affects cells further along its ray.
3. If a Nikolaj program enters a cell already visited by an earlier Nikolaj program moving in the same direction, the earlier program is already ahead on every future cell, so the trailing program can stop immediately.
4. After Nikolaj's step, Petar expands one full breadth-first layer into all adjacent free cells.
5. Capturing free cells as early as possible never hurts Petar: it only blocks Nikolaj earlier and unlocks neighbors sooner.
6. Once Petar's frontier empties, no more cells can be captured, and `petarTail` holds the exact total.

| term | meaning |
|---|---|
| `owner` | cell state: `0` free, `1` victim, `2` Petar, `3` Nikolaj |
| `programFlags` | deduplicates Nikolaj starts sharing cell and direction |
| `visitedDir` | direction bits already traversed by Nikolaj at each cell |
| `nikolajCurrent` | active Nikolaj `(cell, dir)` frontier for the current step |
| `petarQueue` | breadth-first queue of cells captured by Petar |

A worked trace from the sample follows.

```
step 0: Petar owns (1,3)
step 1: Nikolaj captures (2,1) and (3,5); Petar captures (2,3)
step 2: Nikolaj captures (2,2) and (3,4); Petar captures (2,4) and (3,3)
step 3: Nikolaj hits Petar at (2,3) and (3,3) and segfaults
result: Petar captures all 18 remaining reachable cells
```

Both Nikolaj programs terminate on Petar's cells at step 3, leaving 18 cells for Petar.

## Code

**Bulk input and hand scanner.** The reader loads stdin in 64 KiB chunks and parses integers and directions.

```nim
const flushBlockBytes = 1 shl 17

proc readStreamBytes(): string =
  var resultText = ""
  var chunk = newString(1 shl 16)
  while true:
    let got = readBuffer(stdin, addr chunk[0], chunk.len)
    if got <= 0:
      break
    let oldLength = resultText.len
    resultText.setLen(oldLength + got)
    copyMem(addr resultText[oldLength], addr chunk[0], got)
  return resultText

var inputData = readStreamBytes()
var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Reading stdin in large blocks avoids per-line overhead when `programCount` reaches 500000.

**Grid and initial frontiers.** Each cell records its initial owner and deduplicated Nikolaj starts.

```nim
let rowCount = nextInt(inputData, scanPos)
let columnCount = nextInt(inputData, scanPos)
let cellCount = rowCount * columnCount

var owner = newSeq[uint8](cellCount)
var startIndex = 0
for rowIndex in 0 .. rowCount - 1:
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos += 1
  let rowOffset = rowIndex * columnCount
  for columnIndex in 0 .. columnCount - 1:
    let cellChar = inputData[scanPos + columnIndex]
    if cellChar == '#':
      owner[rowOffset + columnIndex] = 1'u8
    elif cellChar == 'S':
      owner[rowOffset + columnIndex] = 2'u8
      startIndex = rowOffset + columnIndex
  scanPos += columnCount

var programFlags = newSeq[uint8](cellCount)
var nikolajCurrent = newSeq[int32]()
var nikolajNext = newSeq[int32]()
let programCount = nextInt(inputData, scanPos)
for programIndex in 0 .. programCount - 1:
  let startRow = nextInt(inputData, scanPos) - 1
  let startColumn = nextInt(inputData, scanPos) - 1
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos += 1
  let directionChar = inputData[scanPos]
  scanPos += 1
  let cellIndex = startRow * columnCount + startColumn
  if owner[cellIndex] != 0'u8:
    continue
  var directionCode = -1
  case directionChar
  of 'R':
    directionCode = 0
  of 'L':
    directionCode = 1
  of 'D':
    directionCode = 2
  of 'U':
    directionCode = 3
  else:
    discard
  if directionCode >= 0:
    let directionBit = uint8(1 shl directionCode)
    if (programFlags[cellIndex] and directionBit) == 0'u8:
      programFlags[cellIndex] = programFlags[cellIndex] or directionBit
      nikolajCurrent.add int32((cellIndex shl 2) or directionCode)
```

A Nikolaj program starting on `S` or `#` terminates immediately and is skipped. Each unique `(cell, direction)` pair is packed into one `int32`.

**Lockstep simulation and output.** Nikolaj steps first on every turn, followed by one layer of Petar's breadth-first expansion.

```nim
var visitedDir = newSeq[uint8](cellCount)
var petarQueue = newSeq[int32](cellCount)
var petarHead = 0
var petarTail = 0
petarQueue[0] = int32(startIndex)
petarTail = 1

while petarHead < petarTail:
  nikolajNext.setLen 0
  for itemIndex in 0 .. nikolajCurrent.len - 1:
    let encoded = int(nikolajCurrent[itemIndex])
    let cellIndex = encoded shr 2
    let directionCode = encoded and 3
    if owner[cellIndex] == 1'u8 or owner[cellIndex] == 2'u8:
      continue
    let directionBit = uint8(1 shl directionCode)
    if (visitedDir[cellIndex] and directionBit) != 0'u8:
      continue
    visitedDir[cellIndex] = visitedDir[cellIndex] or directionBit
    owner[cellIndex] = 3'u8
    if directionCode == 0:
      if (cellIndex mod columnCount) + 1 < columnCount:
        nikolajNext.add int32(((cellIndex + 1) shl 2) or 0)
    elif directionCode == 1:
      if (cellIndex mod columnCount) > 0:
        nikolajNext.add int32(((cellIndex - 1) shl 2) or 1)
    elif directionCode == 2:
      if cellIndex + columnCount < cellCount:
        nikolajNext.add int32(((cellIndex + columnCount) shl 2) or 2)
    else:
      if cellIndex >= columnCount:
        nikolajNext.add int32(((cellIndex - columnCount) shl 2) or 3)
  swap(nikolajCurrent, nikolajNext)

  let layerEnd = petarTail
  while petarHead < layerEnd:
    let currentIndex = int(petarQueue[petarHead])
    petarHead += 1
    let currentRow = currentIndex div columnCount
    let currentColumn = currentIndex - currentRow * columnCount
    if currentRow > 0:
      let neighbor = currentIndex - columnCount
      if owner[neighbor] == 0'u8:
        owner[neighbor] = 2'u8
        petarQueue[petarTail] = int32(neighbor)
        petarTail += 1
    if currentRow + 1 < rowCount:
      let neighbor = currentIndex + columnCount
      if owner[neighbor] == 0'u8:
        owner[neighbor] = 2'u8
        petarQueue[petarTail] = int32(neighbor)
        petarTail += 1
    if currentColumn > 0:
      let neighbor = currentIndex - 1
      if owner[neighbor] == 0'u8:
        owner[neighbor] = 2'u8
        petarQueue[petarTail] = int32(neighbor)
        petarTail += 1
    if currentColumn + 1 < columnCount:
      let neighbor = currentIndex + 1
      if owner[neighbor] == 0'u8:
        owner[neighbor] = 2'u8
        petarQueue[petarTail] = int32(neighbor)
        petarTail += 1

appendOutput($petarTail)
outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

`visitedDir` caps total Nikolaj transitions at four per cell, and `petarQueue` visits each cell at most once.

## Complexity

Each `(cell, direction)` state is visited at most once by Nikolaj, and each cell enters Petar's queue at most once.

| phase | time | space |
|---|---|---|
| input read | one pass over stdin bytes | one input string |
| program setup | one pass over `programCount` | flag and frontier arrays |
| lockstep simulation | at most 4 Nikolaj steps and 1 Petar visit per cell | owner, visited, and queue arrays |
| output | one line | block buffer |

| measure | Big O |
|---|---|
| time | O(rows · columns + programCount) |
| space | O(rows · columns) |

Precomputing Nikolaj deadlines without simulating segfaults fails when Petar cuts a ray short and detours behind it; lockstep simulation with per-direction deduplication stays linear and exact.
