# ENEMY — Eliminate The Enemies (SPOJ)

<https://www.spoj.com/problems/ENEMY/>

## Problem

Count every route that visits all open cells of a grid exactly once, moving only up, down, left or right. Blocked cells are walls. Different starting cells and different orders count as different routes.

Each case starts with m and n. The next m lines contain n characters, where a dot is open and an asterisk is blocked. A case with zeros ends the input. Print one count per case modulo 1000000007.

| item | bound |
|---|---|
| rows m | up to 100 |
| columns n | up to 7 |
| test cases | up to 50 |
| judge limit | 100 ms, 1536 MB |

The narrow width makes a column profile feasible, and the profile is what keeps the work small.

Sample input:

```
3 3
...
.*.
...
3 7
...*...
.*.*.*.
.......
3 3
***
*.*
***
0 0
```

Sample output:

```
16
8
1
```

The first grid is a ring of eight cells, and removing any ring edge gives one route in each direction.

## Idea

Sweep the grid like a zipper closing cell by cell, and remember only the loose ends that cross the current row. This is a profile dynamic program. Each column plug carries the label of the chain it belongs to, and up to two markers record chains whose far end already stopped inside the grid. One cell has at most four edge choices, so one state costs O(1) work.

Two bookkeeping tricks keep the constant small. Every distinct contour state gets a dense number, so the live tables are plain arrays instead of hash maps. Every (cell shape, state) step is computed once and stored, so the hundred rows of a tall grid and the repeated shapes of later cases reuse it. Together they turn a hash lookup and a label rewrite per state into one array read.

Enumerating whole routes from every start grows exponentially. The profile keeps only the seven-column frontier, and the cache removes repeated work. Sweep once, merge labels, and double the completed count for the two travel directions.

## Why It Works

1. Every open cell has path degree one or two, except the one-cell grid where it has degree zero.
2. The contour stores one plug per column, holding the component label of an open edge crossing it.
3. Equal labels at two contour positions mean the same chain, so joining them would close a cycle and is rejected.
4. An endpoint marker records a chain whose other end lies inside the processed region. At most two markers can coexist.
5. At the end, a state with no plugs and no markers is one completed undirected path, and two directions double it.
6. A step depends only on the state and four shape flags: blocked, right open, down open, last free cell. Labels are renumbered by first appearance, so equal shapes share one key and one cached step.

| term | meaning |
|---|---|
| `canonicalKey` | compact state with labels numbered by first appearance |
| `stateId` | dense number of one contour state |
| `transitionBlocks` | cached successors of one (cell shape, state) pair |
| `currentWays` | counts for the states alive at the current cell |
| `followingWays` | counts after the cell step |

The two marker slots keep partial chains distinct until they merge. The cache stores successors only, because every edge choice has weight one.

A trace of the 2x2 grid, produced by the generator:

| stage | live states | what it means |
|---|---|---|
| start | 1 | empty contour |
| cell (0,0) | 3 | one chain, or one chain stubbed on the right or the bottom |
| cell (0,1) | 4 | the first row is closed |
| row shift | 4 | four open ends wait for the second row |
| cell (1,0) | 4 | the ends start joining |
| cell (1,1) | 1 | every end is closed, and the state holds 4 paths |
| answer | 8 | doubling gives the two directions |

The live-state count never exceeds the number of legal contour patterns, which is a few thousand for seven columns.

## Code

**State encoding.** One 64-bit key holds eight column labels and two markers, four bits each.

```nim
const flushBlockBytes = 1 shl 17
const moduloValue = 1000000007
const emptyKey = -1'i64
const slotFieldMask = 0xFFFFFFFF'i64
const markerFieldMask = 0xFFFFFFFF00000000'i64
const idHashBits = 16
const idHashSize = 1 shl idHashBits
const contextCount = 128
const transitionStride = 5

type RouteSolver = object
  stateKeys: seq[int64]
  hashKeys: seq[int64]
  hashIds: seq[int32]
  currentWays: seq[int64]
  followingWays: seq[int64]
  currentIds: seq[int32]
  followingIds: seq[int32]
  touchStamp: seq[int32]
  generation: int32
  transitionBlocks: array[contextCount, seq[int32]]
  activeContexts: seq[int]
  shiftTargets: seq[int32]

proc putSlot(key: int64, slotIndex: int, label: int): int64 {.inline.} =
  let shift = 4 * slotIndex
  return (key and not (15'i64 shl shift)) or (int64(label) shl shift)

proc markerCount(key: int64): int {.inline.} =
  var count = 0
  if ((key shr 32) and 15) != 0:
    count += 1
  if ((key shr 36) and 15) != 0:
    count += 1
  return count

proc markerPresent(key: int64, label: int): bool {.inline.} =
  return ((key shr 32) and 15) == int64(label) or ((key shr 36) and 15) == int64(label)

proc addMarker(key: int64, label: int): int64 {.inline.} =
  if ((key shr 32) and 15) == 0:
    return key or (int64(label) shl 32)
  if ((key shr 36) and 15) == 0:
    return key or (int64(label) shl 36)
  return key

proc removeMarker(key: int64, label: int): int64 {.inline.} =
  let first = int((key shr 32) and 15)
  let second = int((key shr 36) and 15)
  if first == label:
    return (key and not (15'i64 shl 32)) or (int64(second) shl 32)
  if second == label:
    return key and not (15'i64 shl 36)
  return key

proc canonicalKey(key: int64): int64 {.inline.} =
  var labelMap: uint64 = 0
  var nextLabel = 0
  var normalized: int64 = 0
  var scanKey = key
  for slotIndex in 0 .. 7:
    let label = int(scanKey and 15)
    scanKey = scanKey shr 4
    if label != 0:
      var mapped = int((labelMap shr (4 * label)) and 15)
      if mapped == 0:
        nextLabel += 1
        mapped = nextLabel
        labelMap = labelMap or (uint64(mapped) shl (4 * label))
      normalized = normalized or (int64(mapped) shl (4 * slotIndex))
  var firstOut = 0
  var secondOut = 0
  let markerOne = int((key shr 32) and 15)
  if markerOne != 0:
    firstOut = int((labelMap shr (4 * markerOne)) and 15)
  let markerTwo = int((key shr 36) and 15)
  if markerTwo != 0:
    let mapped = int((labelMap shr (4 * markerTwo)) and 15)
    if mapped != firstOut:
      secondOut = mapped
  if firstOut > secondOut:
    swap firstOut, secondOut
  return normalized or (int64(firstOut) shl 32) or (int64(secondOut) shl 36)
```

Clearing and reading a label is a shift and a mask, never a division.
Renumbering walks the key once and maps labels through a 64-bit register.
Markers are compacted and sorted so the same shape always yields the same key.

**Cell steps.** A blocked cell only passes states with two empty plugs; an open cell branches over its free edges.

```nim
proc nextStates(key: int64, columnIndex: int, rightAvailable: bool, downAvailable: bool,
                blocked: bool, isLastFree: bool, outKeys: var array[4, int64]): int =
  let leftShift = 4 * (columnIndex - 1)
  let upShift = 4 * columnIndex
  let leftUpMask = not ((15'i64 shl leftShift) or (15'i64 shl upShift))
  let upPlug = int((key shr upShift) and 15)
  let leftPlug = int((key shr leftShift) and 15)
  if blocked:
    if leftPlug == 0 and upPlug == 0:
      outKeys[0] = key
      return 1
    return 0
  if upPlug != 0 and upPlug == leftPlug:
    return 0
  let workKey = key and leftUpMask
  var count = 0
  if upPlug == 0 and leftPlug == 0:
    let freshLabel = 15
    if rightAvailable and downAvailable:
      outKeys[count] = canonicalKey(putSlot(putSlot(workKey, columnIndex - 1, freshLabel), columnIndex, freshLabel))
      count += 1
    if rightAvailable and markerCount(key) < 2:
      outKeys[count] = canonicalKey(addMarker(putSlot(workKey, columnIndex, freshLabel), freshLabel))
      count += 1
    if downAvailable and markerCount(key) < 2:
      outKeys[count] = canonicalKey(addMarker(putSlot(workKey, columnIndex - 1, freshLabel), freshLabel))
      count += 1
  elif upPlug == 0 or leftPlug == 0:
    let plugLabel = if upPlug != 0: upPlug else: leftPlug
    if downAvailable:
      outKeys[count] = canonicalKey(putSlot(workKey, columnIndex - 1, plugLabel))
      count += 1
    if rightAvailable:
      outKeys[count] = canonicalKey(putSlot(workKey, columnIndex, plugLabel))
      count += 1
    if markerPresent(key, plugLabel):
      let clearedKey = removeMarker(workKey, plugLabel)
      if isLastFree and (workKey and slotFieldMask) == 0 and markerCount(clearedKey) == 0:
        outKeys[count] = canonicalKey(clearedKey)
        count += 1
    elif markerCount(key) < 2:
      outKeys[count] = canonicalKey(addMarker(workKey, plugLabel))
      count += 1
  else:
    var rebuilt: int64 = 0
    var scanKey = workKey
    var slotIndex = 0
    while slotIndex <= 7:
      let label = int(scanKey and 15)
      let mapped = if label == leftPlug: upPlug else: label
      rebuilt = rebuilt or (int64(mapped) shl (4 * slotIndex))
      scanKey = scanKey shr 4
      slotIndex += 1
    let candidateSlots = rebuilt or (workKey and markerFieldMask)
    if markerPresent(key, upPlug) and markerPresent(key, leftPlug):
      if isLastFree and (candidateSlots and slotFieldMask) == 0:
        outKeys[count] = canonicalKey(candidateSlots and slotFieldMask)
        count += 1
    else:
      var candidateMarkers = candidateSlots and markerFieldMask
      if ((candidateMarkers shr 32) and 15) == int64(leftPlug):
        candidateMarkers = (candidateMarkers and not (15'i64 shl 32)) or (int64(upPlug) shl 32)
      if ((candidateMarkers shr 36) and 15) == int64(leftPlug):
        candidateMarkers = (candidateMarkers and not (15'i64 shl 36)) or (int64(upPlug) shl 36)
      outKeys[count] = canonicalKey((candidateSlots and slotFieldMask) or candidateMarkers)
      count += 1
  return count
```

Equal incoming labels are rejected because they would close a cycle.
A fresh label of 15 means "new" and the renumbering turns it into the next free label.
A chain may stop on its own cell, and the two-marker merge completes a path.

**State numbers and the step cache.** Each key gets a dense number, and each (shape, state) pair keeps its successor list.

```nim
proc initialStateHash(key: int64): int {.inline.} =
  return int((uint64(key) * 0x9E3779B97F4A7C15'u64) shr (64 - idHashBits))

proc initRouteSolver(): RouteSolver =
  result.hashKeys = newSeq[int64](idHashSize)
  for slotIndex in 0 .. idHashSize - 1:
    result.hashKeys[slotIndex] = emptyKey
  result.hashIds = newSeq[int32](idHashSize)
  result.stateKeys = newSeq[int64](0)
  result.currentWays = newSeq[int64](0)
  result.followingWays = newSeq[int64](0)
  result.currentIds = newSeq[int32](0)
  result.followingIds = newSeq[int32](0)
  result.touchStamp = newSeq[int32](0)
  result.shiftTargets = newSeq[int32](0)
  result.activeContexts = newSeq[int](0)
  result.generation = 0

proc internState(solver: var RouteSolver, key: int64): int32 =
  var slotIndex = initialStateHash(key)
  while true:
    let storedKey = solver.hashKeys[slotIndex]
    if storedKey == key:
      return solver.hashIds[slotIndex]
    if storedKey == emptyKey:
      let stateId = int32(solver.stateKeys.len)
      solver.hashKeys[slotIndex] = key
      solver.hashIds[slotIndex] = stateId
      solver.stateKeys.add key
      solver.currentWays.add 0
      solver.followingWays.add 0
      solver.touchStamp.add 0
      solver.shiftTargets.add -1
      for activeIndex in 0 .. solver.activeContexts.len - 1:
        let activeContext = solver.activeContexts[activeIndex]
        for blockIndex in 0 .. transitionStride - 1:
          solver.transitionBlocks[activeContext].add -1
      return stateId
    slotIndex = (slotIndex + 1) and (idHashSize - 1)

proc materializeContext(solver: var RouteSolver, context: int) =
  if solver.transitionBlocks[context].len > 0:
    return
  let blockLength = solver.stateKeys.len * transitionStride
  solver.transitionBlocks[context] = newSeq[int32](blockLength)
  for blockIndex in 0 .. blockLength - 1:
    solver.transitionBlocks[context][blockIndex] = -1
  solver.activeContexts.add context

proc transitionOffset(solver: var RouteSolver, context: int, stateId: int32): int =
  let blockStart = int(stateId) * transitionStride
  if solver.transitionBlocks[context][blockStart] >= 0:
    return blockStart
  let key = solver.stateKeys[int(stateId)]
  let columnIndex = context and 7
  let rightAvailable = (context and 8) != 0
  let downAvailable = (context and 16) != 0
  let isLastFree = (context and 32) != 0
  let blocked = context >= 64
  var outKeys: array[4, int64]
  let count = nextStates(key, columnIndex, rightAvailable, downAvailable, blocked, isLastFree, outKeys)
  solver.transitionBlocks[context][blockStart] = int32(count)
  for outIndex in 0 .. count - 1:
    let targetId = internState(solver, outKeys[outIndex])
    solver.transitionBlocks[context][blockStart + 1 + outIndex] = targetId
  return blockStart

proc shiftTarget(solver: var RouteSolver, stateId: int32): int32 =
  result = solver.shiftTargets[int(stateId)]
  if result >= 0:
    return
  let key = solver.stateKeys[int(stateId)]
  let shiftedKey = (((key and slotFieldMask) shl 4) and slotFieldMask) or (key and markerFieldMask)
  result = internState(solver, canonicalKey(shiftedKey))
  solver.shiftTargets[int(stateId)] = result
```

A shape packs the column, the three flags and a blocked bit into one small integer.
A block holds a count followed by up to four successor numbers.
The shift to the next row is cached too, because it depends only on the state.

**Input and buffered output.** A word reader takes grid rows, and one buffer holds the answers.

```nim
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

proc nextToken(data: string, pos: var int): string =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  var token = ""
  while pos < data.len and data[pos] > ' ':
    token.add data[pos]
    pos += 1
  return token

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Grid rows are tokens of dots and asterisks.
The zero row terminates the input loop.
Answers leave memory in one large block.

**Sweep and answer.** The cell loop reads one state, follows its cached successors, and accumulates counts modulo the prime.

```nim
proc expandState(solver: var RouteSolver, stateId: int32, ways: int64) {.inline.} =
  if solver.touchStamp[int(stateId)] != solver.generation:
    solver.touchStamp[int(stateId)] = solver.generation
    solver.followingWays[int(stateId)] = ways
    solver.followingIds.add stateId
  else:
    var total = solver.followingWays[int(stateId)] + ways
    if total >= moduloValue:
      total -= moduloValue
    solver.followingWays[int(stateId)] = total

proc countRoutes(solver: var RouteSolver, grid: seq[string], rowCount: int, columnCount: int): int64 =
  var rowsBefore = newSeq[int](rowCount + 1)
  var rowPrefix = newSeq[seq[int]](rowCount)
  for rowIndex in 0 .. rowCount - 1:
    rowPrefix[rowIndex] = newSeq[int](columnCount + 1)
    for columnIndex in 0 .. columnCount - 1:
      let freeCell = grid[rowIndex][columnIndex] == '.'
      rowPrefix[rowIndex][columnIndex + 1] = rowPrefix[rowIndex][columnIndex]
      if freeCell:
        rowPrefix[rowIndex][columnIndex + 1] += 1
    rowsBefore[rowIndex + 1] = rowsBefore[rowIndex] + rowPrefix[rowIndex][columnCount]
  let totalFree = rowsBefore[rowCount]
  if totalFree == 0:
    return 0
  if totalFree == 1:
    return 1
  solver.currentIds.setLen 0
  let startId = internState(solver, 0)
  solver.currentIds.add startId
  solver.currentWays[int(startId)] = 1
  for rowIndex in 0 .. rowCount - 1:
    for columnIndex in 1 .. columnCount:
      let processedBefore = rowsBefore[rowIndex] + rowPrefix[rowIndex][columnIndex - 1]
      let isLastFree = totalFree - processedBefore - 1 == 0
      let rightAvailable = columnIndex < columnCount and grid[rowIndex][columnIndex] == '.'
      let downAvailable = rowIndex + 1 < rowCount and grid[rowIndex + 1][columnIndex - 1] == '.'
      let blockedCell = grid[rowIndex][columnIndex - 1] == '*'
      var context = 0
      if blockedCell:
        context = 64 + columnIndex
      else:
        context = columnIndex
        if rightAvailable:
          context += 8
        if downAvailable:
          context += 16
        if isLastFree:
          context += 32
      materializeContext(solver, context)
      solver.generation += 1
      solver.followingIds.setLen 0
      for activeIndex in 0 .. solver.currentIds.len - 1:
        let stateId = solver.currentIds[activeIndex]
        let ways = solver.currentWays[int(stateId)]
        let blockStart = transitionOffset(solver, context, stateId)
        let count = int(solver.transitionBlocks[context][blockStart])
        for outIndex in 1 .. count:
          expandState(solver, solver.transitionBlocks[context][blockStart + outIndex], ways)
      swap solver.currentIds, solver.followingIds
      swap solver.currentWays, solver.followingWays
    solver.generation += 1
    solver.followingIds.setLen 0
    for activeIndex in 0 .. solver.currentIds.len - 1:
      let stateId = solver.currentIds[activeIndex]
      let ways = solver.currentWays[int(stateId)]
      expandState(solver, shiftTarget(solver, stateId), ways)
    swap solver.currentIds, solver.followingIds
    swap solver.currentWays, solver.followingWays
  var answer: int64 = 0
  for activeIndex in 0 .. solver.currentIds.len - 1:
    let stateId = solver.currentIds[activeIndex]
    if solver.stateKeys[int(stateId)] == 0:
      answer = solver.currentWays[int(stateId)]
  return (answer * 2) mod moduloValue
```

A generation stamp marks which counts are live, so no table is cleared between cells.
The two count arrays swap instead of copying.
The final zero state is doubled for the two travel directions.

**Driver.** Cases are read until the zero pair.

```nim
var routeSolver = initRouteSolver()
while true:
  let rowCount = nextInt(inputData, scanPos)
  let columnCount = nextInt(inputData, scanPos)
  if rowCount == 0 and columnCount == 0:
    break
  var grid = newSeq[string](rowCount)
  for rowIndex in 0 .. rowCount - 1:
    grid[rowIndex] = nextToken(inputData, scanPos)
  appendOutput($(countRoutes(routeSolver, grid, rowCount, columnCount)))
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

## Complexity

The frontier width keeps both the state count and the cache small.

| phase | time | space |
|---|---|---|
| input read | one pass over the grid rows | one input string |
| cell sweep | one cached step per live state per cell | two count arrays |
| cache build | one build per (cell shape, state) pair | one block per pair |
| row shift | one cached step per live state per row | one count array |
| output | one buffered line per case | block buffer |

| measure | Big O |
|---|---|
| time | O(m * n * S) per case, with S live states and a one-time build of O(C * U) |
| space | O(S + C * U), with C at most 63 cell shapes and U states ever seen |

S here is a few thousand at most and C is a small constant, so one cell costs one array read per successor. Trying every route from every start is exponential in the number of open cells. Sweep the grid once, reuse every step, and multiply the completed count by two.
