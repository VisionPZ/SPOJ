# BAT4 — BATMAN4 (SPOJ)

<https://www.spoj.com/problems/BAT4/>

## Problem

A flyer crosses an N by N grid of building heights from the top-left cell to the bottom-right cell. It moves only right or down. Each move spends one time unit per unit of height change, up or down.

Every route has a step size: its largest single height change. The flyer first makes that step size as small as possible. Among routes with that best step size, he wants the most time left, which means the least total time spent. The first hop onto the top-left building costs its height and counts as a step.

The output is `YES : D T`, where D is the smallest step size and T is the time left. When the trip spends the whole budget, the answer is `NO`.

| item | bound |
|---|---|
| grid size N | 1 to 20 |
| time budget M | 1 to 100 |
| building height | 0 to 1023 |
| judge limit | 1000 ms, 1536 MB |

Sample input:

```
1
3 40
2 4 3
4 5 3
2 4 6
```

Sample output:

```
YES : 2 32
```

## Idea

A route is rated by its steepest step, like a staircase rated by its tallest riser. A minimax sweep finds the smallest rating for each cell. A cheapest-route sweep then finds the least travel time that respects the final rating.

Each cell is read twice, so one case costs O(N^2). Walking every route would visit a binomial number of paths.

## Why It Works

1. Moves go only right or down, so both predecessors of a cell are ready before it is read.
2. A move costs the absolute height difference.
3. A route's rating is its largest single move, first hop included.
4. A cell rating is the smaller of its two predecessor ratings, raised to the incoming step.
5. The bottom-right rating is the smallest rating any route can have.
6. The first hop sets a floor, so the reported D is at least the height of the top-left cell.
7. With D fixed, the second sweep keeps the cheapest arrival per cell and skips every step above D.
8. The cheapest arrival leaves the most time on the clock.
9. A route that spends the whole budget leaves no time, and that route prints `NO`.

| term | meaning |
|---|---|
| `climbLimits` | best rating to reach each cell |
| `worstClimb` | rating of the whole route, at least the first hop |
| `shortestTimes` | least travel time to each cell under the rating |
| `travelTime` | first hop plus the least travel time |
| `timeBudget` | starting budget M |

A script trace uses the sample grid and budget 40:

```
rating grid    0 2 2
               2 2 2
               2 2 2
route rating   2
cheapest steps 2 + 1 + 1 + 2 = 6
first hop      2
travel time    2 + 6 = 8
time left      40 - 8 = 32
```

The trace reproduces the sample output `YES : 2 32`.

## Code

**Input, output and integer scan.** One read of stdin, one growing buffer, one final flush.

```nim
const flushBlockBytes = 1 shl 17
const unreachableCost = 1000000000

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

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

The scanner has no sign branch, and every value is non-negative. The buffer flushes at 128 KiB.

**Case read and rating sweep.** Each cell combines both predecessor ratings with the step into it.

```nim
let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let gridSize = nextInt(inputData, scanPos)
  let timeBudget = nextInt(inputData, scanPos)
  var buildingHeights = newSeq[seq[int]](gridSize)
  for rowIndex in 0 .. gridSize - 1:
    buildingHeights[rowIndex] = newSeq[int](gridSize)
    for colIndex in 0 .. gridSize - 1:
      buildingHeights[rowIndex][colIndex] = nextInt(inputData, scanPos)
  var climbLimits = newSeq[seq[int]](gridSize)
  for rowIndex in 0 .. gridSize - 1:
    climbLimits[rowIndex] = newSeq[int](gridSize)
  for rowIndex in 0 .. gridSize - 1:
    for colIndex in 0 .. gridSize - 1:
      if rowIndex == 0 and colIndex == 0:
        climbLimits[rowIndex][colIndex] = 0
      else:
        var bestClimb = unreachableCost
        if rowIndex > 0:
          var stepSize = buildingHeights[rowIndex][colIndex] - buildingHeights[rowIndex - 1][colIndex]
          if stepSize < 0:
            stepSize = -stepSize
          var candidate = climbLimits[rowIndex - 1][colIndex]
          if stepSize > candidate:
            candidate = stepSize
          if candidate < bestClimb:
            bestClimb = candidate
        if colIndex > 0:
          var stepSize = buildingHeights[rowIndex][colIndex] - buildingHeights[rowIndex][colIndex - 1]
          if stepSize < 0:
            stepSize = -stepSize
          var candidate = climbLimits[rowIndex][colIndex - 1]
          if stepSize > candidate:
            candidate = stepSize
          if candidate < bestClimb:
            bestClimb = candidate
        climbLimits[rowIndex][colIndex] = bestClimb
  var worstClimb = climbLimits[gridSize - 1][gridSize - 1]
  if buildingHeights[0][0] > worstClimb:
    worstClimb = buildingHeights[0][0]
```

The start cell carries no step. The first hop lifts the final rating to at least its height.

**Cheapest-route sweep and answer.** Each reachable cell relaxes its two successors.

```nim
  var shortestTimes = newSeq[seq[int]](gridSize)
  for rowIndex in 0 .. gridSize - 1:
    shortestTimes[rowIndex] = newSeq[int](gridSize)
    for colIndex in 0 .. gridSize - 1:
      shortestTimes[rowIndex][colIndex] = unreachableCost
  shortestTimes[0][0] = 0
  for rowIndex in 0 .. gridSize - 1:
    for colIndex in 0 .. gridSize - 1:
      let spentTime = shortestTimes[rowIndex][colIndex]
      if spentTime == unreachableCost:
        continue
      for successor in 0 .. 1:
        var nextRow = rowIndex
        var nextCol = colIndex
        if successor == 0:
          nextRow += 1
        else:
          nextCol += 1
        if nextRow >= gridSize or nextCol >= gridSize:
          continue
        var stepSize = buildingHeights[nextRow][nextCol] - buildingHeights[rowIndex][colIndex]
        if stepSize < 0:
          stepSize = -stepSize
        if stepSize > worstClimb:
          continue
        let candidate = spentTime + stepSize
        if candidate < shortestTimes[nextRow][nextCol]:
          shortestTimes[nextRow][nextCol] = candidate
  let travelTime = buildingHeights[0][0] + shortestTimes[gridSize - 1][gridSize - 1]
  if travelTime >= timeBudget:
    appendOutput("NO")
  else:
    appendOutput("YES : " & $worstClimb & " " & $(timeBudget - travelTime))
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

Steps above the rating are skipped. `travelTime` adds the first hop, and the budget check answers `NO` when no time would remain.

## Complexity

| phase | time | space |
|---|---|---|
| input read | one pass over the heights | one input string |
| rating sweep | one pass over N by N cells | N by N values |
| cheapest sweep | one pass over N by N cells | N by N values |

| measure | Big O |
|---|---|
| time per case | O(N^2) |
| space per case | O(N^2) |

Walking every right-down route would enumerate a binomial number of paths.

Rate the route first, price it second, one sweep each.
