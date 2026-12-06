# ULASER — Union Laser (SPOJ)

<https://www.spoj.com/problems/ULASER/>

## Problem

Trace a 45-degree laser inside a union of rectangles and report its first self-collision. The beam starts at an integer point inside the union and points down and right. It bounces off the union boundary until it meets an earlier point on its path.

The first line holds N, the number of boxes. The second line holds the laser coordinates A and B. Each following line holds x1, y1, x2, y2, the opposite corners of one axis-aligned rectangle. N ranges from 1 to 10000, and every coordinate has absolute value at most 3000.

If the beam meets the laser itself, print the time and “Broken equipment” on two lines. Otherwise print the time and the x and y coordinates of the first self-collision. If no collision occurs, print “Time limit exceeded”. Round each number to one decimal place.

| item | bound |
|---|---|
| boxes N | 1 to 10000 |
| coordinates | −3000 to 3000 |
| speed | √2 units per second |
| judge limit | 3000 ms, 1536 MB |

One diagonal crossing takes one second, so time is an integer or a half integer.

Sample input:

```
7
0 4
-1 5 1 -1
0 -2 4 2
0 -4 1 2
2 -4 5 -1
5 2 7 4
3 -5 4 -4
0 -6 3 -4
```

Sample output:

```
12.0
0.0 0.0
```

## Idea

Picture the beam walking diagonally across square floor tiles, one tile per second, after stamping all boxes onto the floor with a 2D difference grid (four corner marks per box, swept once). Mark each tile with bit flags for occupancy, visited corners, and diagonal direction, so a later crossing catches the earlier path in constant time.

A naive nested loop over each box's cells costs O(N * W * H), which times out when 10000 large boxes overlap. A 2D difference array builds the union grid in O(N + W * H), and the discrete billiard simulation takes O(1) per step.

## Why It Works

1. A rectangle covers unit cells with x from min(x1, x2) to max(x1, x2) − 1, and similarly for y.
2. Adding +1 at (lowerX, lowerY) and (upperX, upperY) and −1 at (lowerX, upperY) and (upperX, lowerY) turns a 2D prefix sum into each cell's coverage count.
3. From corner (x, y) with step (dx, dy), the beam crosses the cell (x + min(0, dx), y + min(0, dy)) in one second.
4. At a corner, the beam continues only when the forward cell and both side cells lie in the union.
5. One missing side cell reflects the matching component: stepX flips for a vertical edge, stepY for a horizontal edge.
6. Two missing side cells, or a missing forward cell with both sides present, make a head-on corner and stop the beam.
7. Opposite diagonals of one cell cross at its center, at time t + 0.5 and coordinates (cellX + 0.5, cellY + 0.5).
8. Reaching a marked lattice point at time t ends the trace at that point.

| term | meaning |
|---|---|
| `diffGrid` | 16-bit 2D difference table for O(1) box stamping |
| `gridFlags` | packed byte per cell holding occupancy, corner visit, and diagonal bits |
| `headOn` | true when the corner reverses the beam and ends the trace |
| `formatHalf` | prints twice an integer as a one-decimal string |

Storing times and coordinates doubled keeps every printed value exact.

The script trace for the sample gives:

```
t=0  ( 0, 4) step ( 1,-1)
t=1  ( 1, 3) vertical edge, flip stepX
t=4  ( 0, 0) first visit
t=6  ( 2,-2) horizontal edge, flip stepY
t=12 ( 0, 0) revisited
```

The trace ends at the first revisit, so the output is 12.0 and 0.0 0.0.

## Code

**Input and formatting.** The scanner accepts negative coordinates and the formatter prints halves exactly.

```nim
const flushBlockBytes = 1 shl 17
const firstDigitValue = 48
const initialStepX = 1
const initialStepY = -1
const flagOccupied = 1'u8
const flagVisitedPoint = 2'u8
const flagDiagPos = 4'u8
const flagDiagNeg = 8'u8

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and data[pos] != '-' and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var negative = false
  if pos < data.len and data[pos] == '-':
    negative = true
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  if negative:
    return -value
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc formatHalf(doubledValue: int): string =
  var negative = false
  var magnitude = doubledValue
  if magnitude < 0:
    negative = true
    magnitude = -magnitude
  let wholePart = magnitude div 2
  let halfPart = magnitude mod 2
  result = (if negative: "-" else: "") & $wholePart & (if halfPart == 1: ".5" else: ".0")
```

Four bit constants pack all per-cell state into one byte.
The scanner handles negative coordinates without allocating tokens.
Doubled integers keep `.0` and `.5` formatting exact.

**2D difference union grid.** Four corner updates per box and one prefix-sum sweep build the occupied mask.

```nim
let boxCount = nextInt(inputData, scanPos)
let laserX = nextInt(inputData, scanPos)
let laserY = nextInt(inputData, scanPos)
var boxCorners = newSeq[int](boxCount * 4)
var minCellX = 0
var maxCellX = 0
var minCellY = 0
var maxCellY = 0
for boxIndex in 0 .. boxCount - 1:
  let firstX = nextInt(inputData, scanPos)
  let firstY = nextInt(inputData, scanPos)
  let secondX = nextInt(inputData, scanPos)
  let secondY = nextInt(inputData, scanPos)
  let lowerX = min(firstX, secondX)
  let upperX = max(firstX, secondX)
  let lowerY = min(firstY, secondY)
  let upperY = max(firstY, secondY)
  boxCorners[boxIndex * 4] = lowerX
  boxCorners[boxIndex * 4 + 1] = lowerY
  boxCorners[boxIndex * 4 + 2] = upperX
  boxCorners[boxIndex * 4 + 3] = upperY
  if boxIndex == 0:
    minCellX = lowerX
    maxCellX = upperX
    minCellY = lowerY
    maxCellY = upperY
  else:
    if lowerX < minCellX: minCellX = lowerX
    if upperX > maxCellX: maxCellX = upperX
    if lowerY < minCellY: minCellY = lowerY
    if upperY > maxCellY: maxCellY = upperY

let gridWidth = maxCellX - minCellX + 1
let gridHeight = maxCellY - minCellY + 1
let gridSize = gridWidth * gridHeight
var diffGrid = newSeq[int16](gridSize)
var gridFlags = newSeq[uint8](gridSize)

proc cellIndex(cellX, cellY: int): int {.inline.} =
  return (cellY - minCellY) * gridWidth + (cellX - minCellX)

proc isOccupied(cellX, cellY: int): bool {.inline.} =
  if cellX < minCellX or cellX >= maxCellX or cellY < minCellY or cellY >= maxCellY:
    return false
  return (gridFlags[cellIndex(cellX, cellY)] and flagOccupied) != 0'u8

for boxIndex in 0 .. boxCount - 1:
  let lowerX = boxCorners[boxIndex * 4] - minCellX
  let lowerY = boxCorners[boxIndex * 4 + 1] - minCellY
  let upperX = boxCorners[boxIndex * 4 + 2] - minCellX
  let upperY = boxCorners[boxIndex * 4 + 3] - minCellY
  if lowerX < upperX and lowerY < upperY:
    diffGrid[lowerY * gridWidth + lowerX] += 1'i16
    diffGrid[lowerY * gridWidth + upperX] -= 1'i16
    diffGrid[upperY * gridWidth + lowerX] -= 1'i16
    diffGrid[upperY * gridWidth + upperX] += 1'i16

var colAccum = newSeq[int32](gridWidth)
for row in 0 .. gridHeight - 2:
  let rowBase = row * gridWidth
  var activeCount = 0'i32
  for col in 0 .. gridWidth - 2:
    colAccum[col] += int32(diffGrid[rowBase + col])
    activeCount += colAccum[col]
    if activeCount > 0'i32:
      gridFlags[rowBase + col] = flagOccupied
diffGrid.setLen 0
```

At most 10000 boxes overlap, so `int16` holds every corner delta without overflow.
`colAccum` sweeps the 2D prefix sum in one pass and frees `diffGrid` immediately afterward.

**Reflection and collision simulation.** Each step checks three neighbor cells, records the diagonal bit, and tests for revisits.

```nim
gridFlags[cellIndex(laserX, laserY)] = gridFlags[cellIndex(laserX, laserY)] or flagVisitedPoint
var currentX = laserX
var currentY = laserY
var stepX = initialStepX
var stepY = initialStepY
var timeValue = 0
var simulationStep = 0
var finished = false

while simulationStep <= gridSize and not finished:
  let forwardX = currentX + min(0, stepX)
  let forwardY = currentY + min(0, stepY)
  let sideBelowX = currentX + min(0, -stepX)
  let sideBelowY = currentY + min(0, stepY)
  let sideAsideX = currentX + min(0, stepX)
  let sideAsideY = currentY + min(0, -stepY)
  let forwardInside = isOccupied(forwardX, forwardY)
  let sideBelowInside = isOccupied(sideBelowX, sideBelowY)
  let sideAsideInside = isOccupied(sideAsideX, sideAsideY)
  var headOn = false
  if not (forwardInside and sideBelowInside and sideAsideInside):
    if sideBelowInside and not sideAsideInside:
      stepX = -stepX
    elif sideAsideInside and not sideBelowInside:
      stepY = -stepY
    else:
      stepX = -stepX
      stepY = -stepY
      headOn = true
    if headOn:
      appendOutput(formatHalf(timeValue * 2))
      appendOutput("\n")
      appendOutput(formatHalf(currentX * 2))
      appendOutput(" ")
      appendOutput(formatHalf(currentY * 2))
      appendOutput("\n")
      finished = true
      break
  let travelledX = currentX + min(0, stepX)
  let travelledY = currentY + min(0, stepY)
  let diagFlag = if stepX == stepY: flagDiagPos else: flagDiagNeg
  let oppositeFlag = if stepX == stepY: flagDiagNeg else: flagDiagPos
  let travelledIndex = cellIndex(travelledX, travelledY)
  let cellState = gridFlags[travelledIndex]
  if (cellState and oppositeFlag) != 0'u8:
    appendOutput(formatHalf(timeValue * 2 + 1))
    appendOutput("\n")
    appendOutput(formatHalf(travelledX * 2 + 1))
    appendOutput(" ")
    appendOutput(formatHalf(travelledY * 2 + 1))
    appendOutput("\n")
    finished = true
    break
  gridFlags[travelledIndex] = cellState or diagFlag
  let nextX = currentX + stepX
  let nextY = currentY + stepY
  let nextTime = timeValue + 1
  if nextX == laserX and nextY == laserY:
    appendOutput(formatHalf(nextTime * 2))
    appendOutput("\n")
    appendOutput("Broken equipment")
    appendOutput("\n")
    finished = true
    break
  let nextIndex = cellIndex(nextX, nextY)
  if (gridFlags[nextIndex] and flagVisitedPoint) != 0'u8:
    appendOutput(formatHalf(nextTime * 2))
    appendOutput("\n")
    appendOutput(formatHalf(nextX * 2))
    appendOutput(" ")
    appendOutput(formatHalf(nextY * 2))
    appendOutput("\n")
    finished = true
    break
  gridFlags[nextIndex] = gridFlags[nextIndex] or flagVisitedPoint
  currentX = nextX
  currentY = nextY
  timeValue = nextTime
  simulationStep += 1

if not finished:
  appendOutput("Time limit exceeded")
  appendOutput("\n")

stdout.write outputBuffer
outputBuffer.setLen 0
```

Each cell and lattice point is visited at most once per diagonal or corner, so the trace ends in at most W * H steps.

## Complexity

Let W and H be the bounding-box width and height (at most 6001).

| phase | time | space |
|---|---|---|
| box stamping | O(N) | O(W * H) |
| 2D prefix sweep | O(W * H) | O(W * H) |
| laser trace | O(W * H) | O(W * H) |
| total | O(N + W * H) | O(W * H) |

Direct cell painting takes O(N * W * H), whereas the 2D difference sweep keeps total work linear in the grid area.
