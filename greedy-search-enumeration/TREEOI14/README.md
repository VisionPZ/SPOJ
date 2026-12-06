# TREEOI14 — Trees (SPOJ)

<https://www.spoj.com/problems/TREEOI14/>

## Problem

For every tree in a row, find the smallest disorder coefficient after swapping it with any other tree, or after leaving the row unchanged. Disorder is the sum of absolute height differences between neighbors.

Input gives n, then n heights from 1 to 100000000. Output gives n lines, one minimum disorder per tree position.

| item | bound |
|---|---|
| trees n | 2 to 50000 |
| height h_i | 1 to 100000000 |
| judge limit | 1000 ms, 1536 MB |

The fixed two-neighbor cost shape allows a height sweep instead of testing every pair.

Sample input and output:

```
5
7 4 5 2 5
```

```
7
7
8
7
7
```

The two blocks come from the statement and drive the checks.

## Idea

Think of replacing one tile in a mosaic: only the tile's two neighbors and the other tile's two neighbors change. Write every candidate's cost as a V-shaped function of height, then sweep heights with a range-minimum tree to find the best partner.

The program sorts the inner trees by height. As the sweep passes a neighbor boundary, one tree moves to a new cost state. A single tree with nine minima per node answers all state and offset combinations for one range. Each event and each query costs O(log n). Testing all pairs directly costs O(n^2).

The trick is that a swap's cost change splits into one term for the first position and one term for the second. Each term is a V-shaped function of the incoming height. A height-ordered sweep keeps the best unseen partner in a small set of range minima.

Takeaway: sort by height, move each tree through three states, and read the best partner from nine range minima.

## Why It Works

1. For an inner tree at height x, replacing x costs a constant plus twice the distance from x to its neighbor interval.
2. In a swap the two old local costs cancel, leaving twice the sum of two distance changes.
3. A candidate's cost slope changes only when the swept height crosses its neighbor interval bounds.
4. Sorting candidates by height lets one sweep move each tree through three states: below, inside, above.
5. A range query over ranks splits partners into below, inside and above cases.
6. Three states times three height offsets give nine minima per tree node.
7. End trees, adjacent pairs and swaps with either end use a direct O(1) check, so the nine-slot tree only handles non-adjacent inner pairs.

| term | meaning |
|---|---|
| `distanceValue` | distance from one height to a neighbor interval |
| `stateTrees` | one range-minimum tree with nine values per node |
| `moveEvents` | neighbor-boundary crossings in sweep order |
| `swapDelta` | direct cost change for one pair |

The sweep finds the best inner partner, and the direct checks cover every boundary case.

A traced example uses the sample row:

```
heights: 7 4 5 2 5, base disorder = 3 + 1 + 3 + 3 = 10
swap tree 2 with tree 5: row becomes 7 5 5 2 4
new disorder = 2 + 0 + 3 + 2 = 7
best answer for tree 2 = 7, matching the sample
```

The sample reports the same minimum for each position.

## Code

**Input, output and small helpers.** The reader loads the whole stream, and one buffer carries all output.

```nim
const flushBlockBytes = 1 shl 17
const treeInfinity: int64 = 1000000000000000000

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

proc magnitude(value: int64): int64 =
  if value < 0:
    return -value
  return value

proc distanceToRange(value: int64, low: int64, high: int64): int64 =
  if value < low:
    return low - value
  if value > high:
    return value - high
  return 0
```

`magnitude` avoids signed overflow in differences, and `distanceToRange` measures distance to a neighbor interval.

**Nine-slot range-minimum tree.** One node holds the nine minima, and one update writes only the three slots of one state.

```nim
type NineTree = object
  size: int
  nodes: seq[array[9, int64]]

proc newNineTree(count: int): NineTree =
  var size = 1
  while size < count:
    size = size * 2
  var nodes = newSeq[array[9, int64]](2 * size)
  for nodeIndex in 0 .. nodes.len - 1:
    for slot in 0 .. 8:
      nodes[nodeIndex][slot] = treeInfinity
  return NineTree(size: size, nodes: nodes)

proc setTriple(tree: var NineTree, index: int, slotBase: int,
               first: int64, second: int64, third: int64) =
  var position = index + tree.size
  if tree.nodes[position][slotBase] == first and
      tree.nodes[position][slotBase + 1] == second and
      tree.nodes[position][slotBase + 2] == third:
    return
  tree.nodes[position][slotBase] = first
  tree.nodes[position][slotBase + 1] = second
  tree.nodes[position][slotBase + 2] = third
  position = position shr 1
  while position >= 1:
    let leftNode = position * 2
    let newFirst = min(tree.nodes[leftNode][slotBase], tree.nodes[leftNode + 1][slotBase])
    let newSecond = min(tree.nodes[leftNode][slotBase + 1], tree.nodes[leftNode + 1][slotBase + 1])
    let newThird = min(tree.nodes[leftNode][slotBase + 2], tree.nodes[leftNode + 1][slotBase + 2])
    if tree.nodes[position][slotBase] == newFirst and
        tree.nodes[position][slotBase + 1] == newSecond and
        tree.nodes[position][slotBase + 2] == newThird:
      return
    tree.nodes[position][slotBase] = newFirst
    tree.nodes[position][slotBase + 1] = newSecond
    tree.nodes[position][slotBase + 2] = newThird
    position = position shr 1

proc queryNine(tree: NineTree, left: int, right: int): array[9, int64] =
  var result: array[9, int64]
  for slot in 0 .. 8:
    result[slot] = treeInfinity
  if left > right:
    return result
  var lowCursor = left + tree.size
  var highCursor = right + tree.size
  while lowCursor <= highCursor:
    if (lowCursor and 1) == 1:
      for slot in 0 .. 8:
        result[slot] = min(result[slot], tree.nodes[lowCursor][slot])
      lowCursor += 1
    if (highCursor and 1) == 0:
      for slot in 0 .. 8:
        result[slot] = min(result[slot], tree.nodes[highCursor][slot])
      highCursor -= 1
    lowCursor = lowCursor shr 1
    highCursor = highCursor shr 1
  return result
```

`setTriple` stops as soon as no ancestor minimum changes. `queryNine` visits each canonical node once and keeps nine running minima.

**Events and bounds.** The sweep needs sorted boundary crossings and binary searches over sorted heights.

```nim
type MoveEvent = object
  coordinate: int64
  treeIndex: int
  targetState: int

proc byCoordinate(left: MoveEvent, right: MoveEvent): int =
  if left.coordinate < right.coordinate:
    return -1
  if left.coordinate > right.coordinate:
    return 1
  return 0

proc ascendingHeight(heights: seq[int64], left: int, right: int): int =
  if heights[left] < heights[right]:
    return -1
  if heights[left] > heights[right]:
    return 1
  return 0

proc lowerBound(values: seq[int64], target: int64): int =
  var low = 0
  var high = values.len
  while low < high:
    let middle = (low + high) div 2
    if values[middle] < target:
      low = middle + 1
    else:
      high = middle
  return low

proc upperBound(values: seq[int64], target: int64): int =
  var low = 0
  var high = values.len
  while low < high:
    let middle = (low + high) div 2
    if values[middle] <= target:
      low = middle + 1
    else:
      high = middle
  return low
```

Events carry a height, a tree rank and a target state. The bounds split candidates into below, inside and above the neighbor interval.

**Base disorder and local swap cost.** The direct checks cover the two ends and every adjacent pair.

```nim
let treeCount = nextInt(inputData, scanPos)
var heights = newSeq[int64](treeCount + 1)
for position in 1 .. treeCount:
  heights[position] = int64(nextInt(inputData, scanPos))
var baseDisorder: int64 = 0
for position in 1 .. treeCount - 1:
  baseDisorder = baseDisorder + magnitude(heights[position] - heights[position + 1])
var answers = newSeq[int64](treeCount + 1)
for position in 1 .. treeCount:
  answers[position] = baseDisorder

var lowNeighbor = newSeq[int64](treeCount + 1)
var highNeighbor = newSeq[int64](treeCount + 1)
var distanceValue = newSeq[int64](treeCount + 1)
for position in 2 .. treeCount - 1:
  lowNeighbor[position] = min(heights[position - 1], heights[position + 1])
  highNeighbor[position] = max(heights[position - 1], heights[position + 1])
  distanceValue[position] = distanceToRange(heights[position], lowNeighbor[position], highNeighbor[position])

proc localCost(position: int, replacement: int64): int64 =
  if position == 1:
    return magnitude(replacement - heights[2])
  if position == treeCount:
    return magnitude(heights[treeCount - 1] - replacement)
  return magnitude(heights[position - 1] - heights[position + 1]) +
         2 * distanceToRange(replacement, lowNeighbor[position], highNeighbor[position])

proc swapDelta(leftIndex: int, rightIndex: int): int64 =
  if rightIndex == leftIndex + 1:
    var change: int64 = 0
    if leftIndex > 1:
      change = change + magnitude(heights[leftIndex - 1] - heights[rightIndex]) -
                       magnitude(heights[leftIndex - 1] - heights[leftIndex])
    if rightIndex < treeCount:
      change = change + magnitude(heights[leftIndex] - heights[rightIndex + 1]) -
                        magnitude(heights[rightIndex] - heights[rightIndex + 1])
    return change
  return localCost(leftIndex, heights[rightIndex]) - localCost(leftIndex, heights[leftIndex]) +
         localCost(rightIndex, heights[leftIndex]) - localCost(rightIndex, heights[rightIndex])

for position in [1, treeCount]:
  for other in 1 .. treeCount:
    if other != position:
      let change = if position < other: swapDelta(position, other) else: swapDelta(other, position)
      answers[position] = min(answers[position], baseDisorder + change)
```

An inner tree stores its neighbor interval. An adjacent swap touches three edges, and a non-adjacent swap adds two independent local changes.

**Height sweep.** Ranks order the inner trees, events move them between states, and queries read the best partner.

```nim
var interiorPositions = newSeq[int](treeCount - 2)
for position in 2 .. treeCount - 1:
  interiorPositions[position - 2] = position
interiorPositions.sort(proc(left: int, right: int): int = ascendingHeight(heights, left, right))
var heightAtRank = newSeq[int64](treeCount - 2)
var rankOfPosition = newSeq[int](treeCount + 1)
for rank in 0 .. interiorPositions.len - 1:
  let position = interiorPositions[rank]
  heightAtRank[rank] = heights[position]
  rankOfPosition[position] = rank

var stateTrees = newNineTree(interiorPositions.len)

for position in 2 .. treeCount - 1:
  let rank = rankOfPosition[position]
  let firstValue = lowNeighbor[position] - distanceValue[position]
  stateTrees.setTriple(rank, 0, firstValue - heights[position], firstValue,
                       firstValue + heights[position])

var moveEvents = newSeq[MoveEvent](2 * interiorPositions.len)
var eventCount = 0
for position in 2 .. treeCount - 1:
  moveEvents[eventCount] = MoveEvent(coordinate: lowNeighbor[position],
                                     treeIndex: rankOfPosition[position], targetState: 1)
  eventCount += 1
  moveEvents[eventCount] = MoveEvent(coordinate: highNeighbor[position] + 1,
                                     treeIndex: rankOfPosition[position], targetState: 2)
  eventCount += 1
moveEvents.setLen eventCount
moveEvents.sort(byCoordinate)

var eventCursor = 0
for queryIndex in 0 .. interiorPositions.len - 1:
  let position = interiorPositions[queryIndex]
  let currentHeight = heights[position]
  while eventCursor < moveEvents.len and moveEvents[eventCursor].coordinate <= currentHeight:
    let moveEvent = moveEvents[eventCursor]
    let movedPosition = interiorPositions[moveEvent.treeIndex]
    let target = moveEvent.targetState
    var baseValue: int64 = 0
    if target == 1:
      baseValue = -distanceValue[movedPosition]
    else:
      baseValue = -highNeighbor[movedPosition] - distanceValue[movedPosition]
    var offsetValues = [-heights[movedPosition], 0, heights[movedPosition]]
    stateTrees.setTriple(moveEvent.treeIndex, target * 3, baseValue + offsetValues[0],
                         baseValue + offsetValues[1], baseValue + offsetValues[2])
    stateTrees.setTriple(moveEvent.treeIndex, (target - 1) * 3,
                         treeInfinity, treeInfinity, treeInfinity)
    eventCursor += 1

  var excludedCount = 0
  var excludedStates = newSeq[int](3)
  var excludedRanks = newSeq[int](3)
  var excludedPositions = newSeq[int](3)
  var candidatePosition = position - 1
  while candidatePosition <= position + 1:
    if candidatePosition >= 2 and candidatePosition <= treeCount - 1:
      var currentState = 0
      if currentHeight >= lowNeighbor[candidatePosition] and currentHeight <= highNeighbor[candidatePosition]:
        currentState = 1
      elif currentHeight > highNeighbor[candidatePosition]:
        currentState = 2
      let rank = rankOfPosition[candidatePosition]
      excludedStates[excludedCount] = currentState
      excludedRanks[excludedCount] = rank
      excludedPositions[excludedCount] = candidatePosition
      excludedCount += 1
      stateTrees.setTriple(rank, currentState * 3, treeInfinity, treeInfinity, treeInfinity)
    candidatePosition += 1

  let lowEnd = lowerBound(heightAtRank, lowNeighbor[position]) - 1
  let middleStart = lowEnd + 1
  let middleEnd = upperBound(heightAtRank, highNeighbor[position]) - 1
  let highStart = middleEnd + 1
  var bestCross = treeInfinity
  if lowEnd >= 0 or middleStart <= middleEnd or highStart <= heightAtRank.len - 1:
    let lowValues = stateTrees.queryNine(0, lowEnd)
    let middleValues = stateTrees.queryNine(middleStart, middleEnd)
    let highValues = stateTrees.queryNine(highStart, heightAtRank.len - 1)
    for state in 0 .. 2:
      var common: int64 = 0
      if state == 0:
        common = -currentHeight
      elif state == 2:
        common = currentHeight
      let lowValue = lowValues[state * 3] + common +
                     lowNeighbor[position] - distanceValue[position]
      let middleValue = middleValues[state * 3 + 1] + common -
                        distanceValue[position]
      let highValue = highValues[state * 3 + 2] + common -
                      highNeighbor[position] - distanceValue[position]
      bestCross = min(bestCross, min(lowValue, min(middleValue, highValue)))
  if bestCross < treeInfinity div 2:
    answers[position] = min(answers[position], baseDisorder + 2 * bestCross)

  if position > 1:
    answers[position] = min(answers[position], baseDisorder + swapDelta(position - 1, position))
  if position < treeCount:
    answers[position] = min(answers[position], baseDisorder + swapDelta(position, position + 1))
  answers[position] = min(answers[position], baseDisorder + swapDelta(1, position))
  answers[position] = min(answers[position], baseDisorder + swapDelta(position, treeCount))

  for excludedIndex in 0 .. excludedCount - 1:
    let excludedPosition = excludedPositions[excludedIndex]
    let excludedState = excludedStates[excludedIndex]
    let rank = excludedRanks[excludedIndex]
    var baseValue: int64 = 0
    if excludedState == 0:
      baseValue = lowNeighbor[excludedPosition] - distanceValue[excludedPosition]
    elif excludedState == 1:
      baseValue = -distanceValue[excludedPosition]
    else:
      baseValue = -highNeighbor[excludedPosition] - distanceValue[excludedPosition]
    var offsetValues = [-heights[excludedPosition], 0, heights[excludedPosition]]
    stateTrees.setTriple(rank, excludedState * 3, baseValue + offsetValues[0],
                         baseValue + offsetValues[1], baseValue + offsetValues[2])
```

Events move a tree from the low state to the inside state and then to the high state. Adjacent positions are hidden during the cross query, then restored from the saved values.

**Final output.** Each answer is one line in the shared output buffer.

```nim
for position in 1 .. treeCount:
  appendOutput($answers[position])
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

The buffer flushes in blocks, so the 50 000-line output costs one stream pass.

## Complexity

The sweep touches each tree a constant number of times.

| phase | time | space |
|---|---|---|
| input read | O(n) | O(n) |
| sort and events | O(n log n) | O(n) |
| height sweep | O(n log n), nine values per node | O(9 n) |
| direct checks | O(1) per boundary pair | O(1) |
| output | O(n) | block buffer |

| measure | Big O |
|---|---|
| time | O(n log n) |
| space | O(n) |

Here n is the number of trees. The nine-slot tree keeps the constant small: each event updates one path, and each position makes three range queries. Checking every pair instead costs O(n^2) time.

Takeaway: the sweep turns a quadratic partner search into a logarithmic range query per position.
