# RESOURCE — Resource Management (SPOJ)

<https://www.spoj.com/problems/RESOURCE/>

## Problem

An N by M grid holds stations with given heights; walking steps to adjacent strictly lower stations and spends the height drop. Cable cars jump between any two stations for D dollars with zero effort. Cover every station (revisits allowed) with the fewest rides, then least effort.

Each test case gives N, M, and D, followed by N rows of M station heights. A line with `0 0 0` ends the input. For each test case, print the minimum dollar cost and the minimum effort on one line, separated by a space.

These bounds define the input size and judge limits for each run.

| item | bound |
|---|---|
| rows N | 1 to 15 |
| columns M | 1 to 15 |
| cable car fee D | 1 to 15 |
| station height | at most 100 |
| judge limit | 500 ms, 1536 MB |

The route starts at any station, so the first walk needs no cable ride.

Sample input:

```
2 2 1
1 2
4 3
3 3 7
1 2 1
4 5 3
1 2 1
0 0 0
```

Sample output:

```
0 3
21 8
```

## Idea

Link stations by strict downhill reachability, then match higher exits to lower entries with two greedy bitset passes. Picture linking fallen domino chains end to end: every link glues two walks into one and saves one cable ride.

Because effort telescopes along any downhill walk, total effort depends only on which stations remain unmatched as starts or ends. A greedy bitset matching pass runs twice: ascending to keep the highest ends unmatched, and descending to keep the lowest starts unmatched. A naive route search grows exponentially with grid size, while two word-parallel passes finish in microseconds per grid.

## Why It Works

1. Every allowed trail goes strictly downhill, so the station graph is acyclic and sorts cleanly by height.
2. Allowing revisits turns a walk cover into a chain cover of the reachability order: every transitive link replaces a downhill path with identical telescoping cost.
3. A walk cover corresponds to a bipartite matching between station exits and entries, with walk count equal to stations minus matching size.
4. For any matching M, effort equals the height sum of matched exits minus the height sum of matched entries.
5. Matchable subsets on each side form transversal matroids (collections where greedy selection stays optimal), so ascending left matching minimizes exit sum and descending right matching maximizes entry sum.
6. By the Mendelsohn-Dulmage theorem, one single maximum matching simultaneously achieves both optimal sides, so subtracting their sums gives the exact minimum effort.

These names connect the mathematical proof to the arrays in the program.

| term | meaning |
|---|---|
| `heights` | station height for each grid cell |
| `reach` | 256-bit mask of strictly lower stations reachable from a cell |
| `revReach` | 256-bit mask of strictly higher stations that reach a cell |
| `order` | cell indices sorted by height descending |
| `leftHeightSum` | height sum of exits matched in ascending height order |
| `rightHeightSum` | height sum of entries matched in descending height order |

This script-generated trace runs both greedy passes on the second sample case (`3 3 7`).

```
plateaus: 9
left matched: ['(0,1):2', '(2,1):2', '(1,2):3', '(1,0):4', '(1,1):5'] sum= 16
right matched: ['(1,0):4', '(2,2):1', '(2,0):1', '(0,2):1', '(0,0):1'] sum= 8
walks: 4 rides: 3 cost: 21 effort: 8
```

Matching five pairs reduces nine stations to four walks, giving three cable rides (21 dollars) and effort `16 - 8 = 8`.

## Code

**Constants, state, and bulk I/O.** Fixed arrays fit the largest 15 by 15 grid in four 64-bit words per station.

```nim
const
  maxCells = 225
  wordCount = 4
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  minusByte = 45
  allBitsMask = not 0'u64

var
  heights: array[maxCells, int]
  order: array[maxCells, int]
  directDown: array[maxCells, array[wordCount, uint64]]
  directUp: array[maxCells, array[wordCount, uint64]]
  reach: array[maxCells, array[wordCount, uint64]]
  revReach: array[maxCells, array[wordCount, uint64]]
  unvisited: array[wordCount, uint64]
  matchRight: array[maxCells, int]
  matchLeft: array[maxCells, int]
  inputData = ""
  scanPos = 0
  outputBuffer = ""
```

Using `wordCount = 4` covers 256 bits, which holds all 225 grid stations without heap allocation.

**Digit scanner and block writer.** `nextInt` skips whitespace and parses optional minus signs directly from `inputData`.

```nim
proc nextInt(hasValue: var bool): int =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteVal = int(inputData[scanPos])
    if byteVal == minusByte or (byteVal >= firstDigitValue and byteVal <= firstDigitValue + 9):
      break
    scanPos += 1
  if scanPos >= inputLength:
    hasValue = false
    return 0
  var sign = 1
  if int(inputData[scanPos]) == minusByte:
    sign = -1
    scanPos += 1
  var value = 0
  while scanPos < inputLength:
    let digitVal = int(inputData[scanPos]) - firstDigitValue
    if digitVal < 0 or digitVal > 9:
      break
    value = value * 10 + digitVal
    scanPos += 1
  hasValue = true
  return sign * value

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Checking `minusByte` handles signed heights, and `flushOutput` emits output in 256 KiB blocks.

**Directed links and bitset augmenting paths.** `linkPair` records strictly downhill and uphill bits, and both DFS routines scan only unvisited reachable bits.

```nim
proc linkPair(firstCell: int, secondCell: int) =
  var higherCell = firstCell
  var lowerCell = secondCell
  if heights[secondCell] > heights[firstCell]:
    higherCell = secondCell
    lowerCell = firstCell
  elif heights[firstCell] == heights[secondCell]:
    return
  directDown[higherCell][lowerCell shr 6] = directDown[higherCell][lowerCell shr 6] or (1'u64 shl (lowerCell and 63))
  directUp[lowerCell][higherCell shr 6] = directUp[lowerCell][higherCell shr 6] or (1'u64 shl (higherCell and 63))

proc augmentLeft(leftCell: int): bool =
  for wordIdx in 0 ..< wordCount:
    while true:
      let candMask = reach[leftCell][wordIdx] and unvisited[wordIdx]
      if candMask == 0'u64:
        break
      let bitIdx = countTrailingZeroBits(candMask)
      unvisited[wordIdx] = unvisited[wordIdx] xor (1'u64 shl bitIdx)
      let rightCell = (wordIdx shl 6) + bitIdx
      let ownerLeft = matchRight[rightCell]
      if ownerLeft == -1 or augmentLeft(ownerLeft):
        matchRight[rightCell] = leftCell
        return true
  return false

proc augmentRight(rightCell: int): bool =
  for wordIdx in 0 ..< wordCount:
    while true:
      let candMask = revReach[rightCell][wordIdx] and unvisited[wordIdx]
      if candMask == 0'u64:
        break
      let bitIdx = countTrailingZeroBits(candMask)
      unvisited[wordIdx] = unvisited[wordIdx] xor (1'u64 shl bitIdx)
      let leftCell = (wordIdx shl 6) + bitIdx
      let ownerRight = matchLeft[leftCell]
      if ownerRight == -1 or augmentRight(ownerRight):
        matchLeft[leftCell] = rightCell
        return true
  return false
```

Recomputing `candMask` on every loop step skips bits already marked visited inside recursive calls.

**Closure and matroid matching.** Sorting stations descending lets both closures propagate in one pass before the two greedy matching loops compute the answer.

```nim
    for posIdx in 1 ..< cellCount:
      let keyCell = order[posIdx]
      let keyHeight = heights[keyCell]
      var insertIdx = posIdx - 1
      while insertIdx >= 0 and heights[order[insertIdx]] < keyHeight:
        order[insertIdx + 1] = order[insertIdx]
        insertIdx -= 1
      order[insertIdx + 1] = keyCell
    for rowIdx in 0 ..< rowCount:
      for colIdx in 0 ..< columnCount:
        let cellIdx = rowIdx * columnCount + colIdx
        if rowIdx + 1 < rowCount:
          linkPair(cellIdx, cellIdx + columnCount)
        if colIdx + 1 < columnCount:
          linkPair(cellIdx, cellIdx + 1)
    for posIdx in countdown(cellCount - 1, 0):
      let higherCell = order[posIdx]
      for wordIdx in 0 ..< wordCount:
        reach[higherCell][wordIdx] = directDown[higherCell][wordIdx]
      for wordIdx in 0 ..< wordCount:
        var mask = directDown[higherCell][wordIdx]
        while mask != 0'u64:
          let bitIdx = countTrailingZeroBits(mask)
          mask = mask and (mask - 1'u64)
          let lowerCell = (wordIdx shl 6) + bitIdx
          for innerIdx in 0 ..< wordCount:
            reach[higherCell][innerIdx] = reach[higherCell][innerIdx] or reach[lowerCell][innerIdx]
    for posIdx in 0 ..< cellCount:
      let lowerCell = order[posIdx]
      for wordIdx in 0 ..< wordCount:
        revReach[lowerCell][wordIdx] = directUp[lowerCell][wordIdx]
      for wordIdx in 0 ..< wordCount:
        var mask = directUp[lowerCell][wordIdx]
        while mask != 0'u64:
          let bitIdx = countTrailingZeroBits(mask)
          mask = mask and (mask - 1'u64)
          let higherCell = (wordIdx shl 6) + bitIdx
          for innerIdx in 0 ..< wordCount:
            revReach[lowerCell][innerIdx] = revReach[lowerCell][innerIdx] or revReach[higherCell][innerIdx]
    var leftMatchedCount = 0
    var leftHeightSum: int64 = 0
    for posIdx in countdown(cellCount - 1, 0):
      let leftCell = order[posIdx]
      for wordIdx in 0 ..< wordCount:
        unvisited[wordIdx] = allBitsMask
      if augmentLeft(leftCell):
        leftMatchedCount += 1
        leftHeightSum += int64(heights[leftCell])
    var rightHeightSum: int64 = 0
    for posIdx in 0 ..< cellCount:
      let rightCell = order[posIdx]
      for wordIdx in 0 ..< wordCount:
        unvisited[wordIdx] = allBitsMask
      if augmentRight(rightCell):
        rightHeightSum += int64(heights[rightCell])
    let walkCount = int64(cellCount - leftMatchedCount)
    let rideCount = walkCount - 1
    let visitCost = rideCount * int64(ticketCost)
    let effort = leftHeightSum - rightHeightSum
    if outputBuffer.len >= flushBlockBytes:
      flushOutput()
    outputBuffer.add $visitCost
    outputBuffer.add ' '
    outputBuffer.add $effort
    outputBuffer.add '\n'
```

The ascending left loop keeps the highest walk ends unmatched, and the descending right loop keeps the lowest walk starts unmatched.

## Complexity

Each case has at most 225 stations and 420 adjacent grid links, so every closure and matching array stays fixed in size.

This table breaks down time and space across every phase of the program.

| phase | time | space |
|---|---|---|
| input scan | linear in input bytes | one input string |
| height sort | O(K²) insertion sort | one index array |
| closure build | O(K E / 64) | four bitset arrays of 225 by 4 words |
| matroid matching | O(K³ / 64) per side | two match arrays and one visited mask |
| output write | one line per case | 256 KiB output buffer |

This table states the asymptotic bounds for K stations and E adjacent downhill edges.

| measure | Big O |
|---|---|
| time per case | O(K² + K³ / 64) |
| space per case | O(K² / 64) |
| total for C cases | O(C K³ / 64) |

Direct route enumeration grows exponentially with grid size, while word-parallel matroid matching solves every grid in compact fixed memory.
