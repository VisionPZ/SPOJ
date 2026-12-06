# FUKU11J — Round Trip (SPOJ)

<https://www.spoj.com/problems/FUKU11J/>

## Problem

A round trip goes from town `1` to town `n` and back, paying each town's visa fee only on its first visit. Roads used on the outward leg never descend, and roads used on the return leg never ascend. Report the least total road and fee cost, or `-1` when no trip exists.

Input holds several datasets. Each starts with `n` and `m`, then `n-2` fee and altitude pairs for towns `2` through `n-1`, then `m` directed roads with costs. The line `0 0` ends the input. Output one answer per dataset.

| item | bound |
|---|---|
| towns `n` | 2 to 50 |
| roads `m` | 0 to `n(n-1)` |
| fee `d_i` | 1 to 1000 |
| altitude `e_i` | 1 to 999 |
| towns per altitude | at most 10 |
| road cost `c_j` | 1 to 1000 |
| judge limit | 100 ms, 1536 MB |

Town `1` has altitude `0`, town `n` has altitude `1000`, and neither charges a fee. Math spans `d_i`, `e_i`, and `c_j` index towns and roads, and `2^n` denotes two to the n.

Sample input:

```
3 6
3 1
1 2 1
2 3 1
3 2 1
2 1 1
1 3 4
3 1 4
3 6
5 1
1 2 1
2 3 1
3 2 1
2 1 1
1 3 4
3 1 4
4 5
3 1
3 1
1 2 5
2 3 5
3 4 5
4 2 5
3 1 5
2 1
2 1 1
0 0
```

Sample output:

```
7
8
36
-1
```

## Idea

Reverse the return leg so both legs climb uphill, then walk them together like two hikers who take turns moving forward. The lower hiker always moves first, so only towns at one altitude can still be paid twice. A ten-bit mask records which towns at that altitude already paid their fee, and A* finds the cheapest combined state.

A shortest path on towns alone loses information, because the second visit to a town is free. Keeping both hiker positions and the small mask preserves the fee state without storing all visited towns. A lower bound on the remaining cost lets A* discard states that cannot beat the best trip.

The mask stays small because one altitude holds at most ten towns.

## Why It Works

1. Reversing the return leg turns both legs into paths with nondecreasing altitude.
2. Moving only the lower hiker keeps both hikers within one altitude group at a time.
3. Once a hiker leaves an altitude, no later move can return to that group.
4. The mask marks towns in the current group whose fee was paid already.
5. A move to a new town adds its fee unless its mask bit is set.
6. When both hikers stand on town `n`, the accumulated cost is the answer.
7. A* explores states in order of paid cost plus a lower bound, so the first goal state is optimal.

| term | meaning |
|---|---|
| `goSame`, `goUp` | forward roads split by equal or higher arrival altitude |
| `returnSame`, `returnUp` | reversed roads split the same way |
| `levelOf`, `townBits` | compressed altitude group and its mask bit |
| `paidMask` | ten-bit fee record for the current group |
| `lowerBound` | cheapest remaining edge cost plus cheapest fees above both towns |

A script added the road and fee costs for the sample datasets.

| case | outward leg | outward roads | return leg | return roads | fees | total |
|---|---|---|---|---|---|---|
| 1 | 1-2-3 | 2 | 3-2-1 | 2 | 3 | 7 |
| 2 | 1-3 | 4 | 3-1 | 4 | 0 | 8 |
| 3 | 1-2-3-4 | 15 | 4-2-3-1 | 15 | 6 | 36 |

The fourth case has no return road into town `1`, so it yields `-1`.

## Code

**Input and scanning.** The reader loads all datasets and scans integers by hand.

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
```

The scanner ignores line breaks and spaces.
The whole stream arrives in one buffer.
No token allocation happens.

**Output buffering.** One buffer collects the dataset answers.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Each answer is a single line.
The buffer flushes in 128 KiB blocks.
A final flush closes the stream.

**Edge lists.** Four flat lists split same-level and uphill moves for each hiker.

```nim
proc buildEdges(townCount: int, roads: seq[tuple[first: int, second: int, cost: int]], altitudes: seq[int], wantGo: bool, sameLevel: bool): EdgeList =
  result.startIndex = newSeq[int32](townCount + 1)
  var counts = newSeq[int32](townCount)
  for road in roads:
    let sourceTown = if wantGo: road.first else: road.second
    let usable = if wantGo: altitudes[road.first] <= altitudes[road.second] else: altitudes[road.first] >= altitudes[road.second]
    if usable and ((altitudes[road.first] == altitudes[road.second]) == sameLevel):
      counts[sourceTown] += 1
  var running = 0'i32
  for townIndex in 0 .. townCount - 1:
    result.startIndex[townIndex] = running
    running += counts[townIndex]
  result.startIndex[townCount] = running
  result.packedEdge = newSeq[int32](running)
  var fillIndex = newSeq[int32](townCount)
  for road in roads:
    let sourceTown = if wantGo: road.first else: road.second
    let targetTown = if wantGo: road.second else: road.first
    let usable = if wantGo: altitudes[road.first] <= altitudes[road.second] else: altitudes[road.first] >= altitudes[road.second]
    if usable and ((altitudes[road.first] == altitudes[road.second]) == sameLevel):
      result.packedEdge[result.startIndex[sourceTown] + fillIndex[sourceTown]] = int32(targetTown) or (int32(road.cost) shl 6)
      fillIndex[sourceTown] += 1
```

The target fits in six bits beside the cost.
Same-level moves keep the paid mask.
Uphill moves reset it.

**Priority queue.** A binary heap orders states by cost plus the lower bound.

```nim
proc heapPush(key: int64) =
  heapKeys.add key
  var childIndex = heapKeys.len - 1
  while childIndex > 0:
    let parentIndex = (childIndex - 1) shr 1
    if heapKeys[parentIndex] <= heapKeys[childIndex]:
      break
    swap heapKeys[parentIndex], heapKeys[childIndex]
    childIndex = parentIndex

proc heapPop(): int64 =
  result = heapKeys[0]
  let lastIndex = heapKeys.len - 1
  heapKeys[0] = heapKeys[lastIndex]
  heapKeys.setLen lastIndex
  var parentIndex = 0
  while true:
    let leftIndex = parentIndex * 2 + 1
    if leftIndex >= heapKeys.len:
      break
    let rightIndex = leftIndex + 1
    var smallerIndex = leftIndex
    if rightIndex < heapKeys.len and heapKeys[rightIndex] < heapKeys[leftIndex]:
      smallerIndex = rightIndex
    if heapKeys[parentIndex] <= heapKeys[smallerIndex]:
      break
    swap heapKeys[parentIndex], heapKeys[smallerIndex]
    parentIndex = smallerIndex
```

The key packs the estimate and the state index.
A push sifts up; a pop sifts down.
The smallest estimate leaves first.

**Fee bound.** The estimate counts only fees that cannot be paid yet.

```nim
  for townIndex in 0 .. townCount - 1:
    goFeeBound[townIndex] = reachInfinity
    returnFeeBound[townIndex] = reachInfinity
  goFeeBound[destinationTown] = 0
  returnFeeBound[destinationTown] = 0
  for _ in 0 .. townCount - 1:
    for road in roads:
      if altitudes[road.first] <= altitudes[road.second]:
        var edgeFee = 0'i32
        if levelOf[road.second] > levelOf[road.first]:
          edgeFee = int32(visaFees[road.second])
        if goFeeBound[road.second] < reachInfinity:
          let candidate = edgeFee + goFeeBound[road.second]
          if candidate < goFeeBound[road.first]:
            goFeeBound[road.first] = candidate
      if altitudes[road.first] >= altitudes[road.second]:
        var edgeFee = 0'i32
        if levelOf[road.first] > levelOf[road.second]:
          edgeFee = int32(visaFees[road.first])
        if returnFeeBound[road.first] < reachInfinity:
          let candidate = edgeFee + returnFeeBound[road.first]
          if candidate < returnFeeBound[road.second]:
            returnFeeBound[road.second] = candidate
  for levelIndex in 0 .. levelCount - 1:
    minFeeAbove[levelIndex] = reachInfinity
  for townIndex in 0 .. townCount - 1:
    let levelIndex = int(levelOf[townIndex])
    var townBound = goFeeBound[townIndex]
    if returnFeeBound[townIndex] < townBound:
      townBound = returnFeeBound[townIndex]
    if townBound < minFeeAbove[levelIndex]:
      minFeeAbove[levelIndex] = townBound
```

Towns above the higher hiker are certainly unpaid.
The bound never exceeds the true remaining cost.
The masks inside one altitude still handle the shared fees.

**Lower bound.** Edge distances and the fee bound add into one estimate.

```nim
  for pairIndex in 0 .. townCount * townCount - 1:
    let first = int(pairFirst[pairIndex])
    let second = int(pairSecond[pairIndex])
    let firstLevel = int(levelOf[first])
    let secondLevel = int(levelOf[second])
    let higherLevel = if firstLevel > secondLevel: firstLevel else: secondLevel
    lowerBound[pairIndex] = goToDestination[first] + returnToDestination[second] + minFeeAbove[higherLevel]
```

The estimate depends only on the two town positions.
A* can order states by that estimate.
A stale entry is skipped after a better path arrives.

**Two-hiker search.** The heap pops the cheapest state and moves the lower hiker.

```nim
  while heapKeys.len > 0:
    let packedKey = heapPop()
    let stateIndex = int(packedKey and 0xFFFFFFFF'i64)
    let paidMask = stateIndex and (maskCount - 1)
    let pairIndex = stateIndex shr 10
    let currentCost = int32(packedKey shr 32) - lowerBound[pairIndex]
    let currentStored = distances[stateIndex]
    if (currentStored shr 24) != distanceGeneration or (currentStored and 0xFFFFFF) != currentCost + 1:
      continue
    let firstTown = int(pairFirst[pairIndex])
    let secondTown = int(pairSecond[pairIndex])
    if firstTown == destinationTown and secondTown == destinationTown:
      return currentCost
    let sameLevel = levelOf[firstTown] == levelOf[secondTown]
    var expandUp = sameLevel
    if currentCost < pairBest[pairIndex]:
      pairBest[pairIndex] = currentCost
      expandUp = true
```

A state is valid only when its stored cost matches the key.
Uphill moves repeat when a pair improves.
The same-level moves always run.

```nim
    if levelOf[firstTown] < levelOf[secondTown]:
      var edgeIndex = int(goSame.startIndex[firstTown])
      let edgeEnd = int(goSame.startIndex[firstTown + 1])
      while edgeIndex < edgeEnd:
        let packedEdgeValue = goSame.packedEdge[edgeIndex]
        edgeIndex += 1
        let nextTown = int(packedEdgeValue and targetMask)
        let townFee = int32(visaFees[nextTown])
        var addedCost = int32(packedEdgeValue shr 6)
        if (paidMask and townBits[nextTown]) != 0:
          addedCost -= townFee
        let nextMask = paidMask or townBits[nextTown]
        let nextCost = currentCost + addedCost + townFee
        let nextIndex = int(pairBase[nextTown * townCount + secondTown]) + nextMask
        relaxState(int32(nextIndex), nextCost)
      if expandUp:
        edgeIndex = int(goUp.startIndex[firstTown])
        let upEnd = int(goUp.startIndex[firstTown + 1])
        while edgeIndex < upEnd:
          let packedEdgeValue = goUp.packedEdge[edgeIndex]
          edgeIndex += 1
          let nextTown = int(packedEdgeValue and targetMask)
          let townFee = int32(visaFees[nextTown])
          var addedCost = int32(packedEdgeValue shr 6) + townFee
          var nextMask = 0
          if levelOf[nextTown] >= levelOf[secondTown]:
            nextMask = townBits[secondTown]
            if levelOf[nextTown] == levelOf[secondTown]:
              nextMask = nextMask or townBits[nextTown]
            if nextTown == secondTown:
              addedCost -= townFee
          else:
            nextMask = townBits[nextTown]
          let nextCost = currentCost + addedCost
          let nextIndex = int(pairBase[nextTown * townCount + secondTown]) + nextMask
          relaxState(int32(nextIndex), nextCost)
```

The lower hiker moves along a forward road.
Leaving the altitude group resets the fee mask.
A return to the same town skips its fee.

```nim
    else:
      var edgeIndex = int(returnSame.startIndex[secondTown])
      let edgeEnd = int(returnSame.startIndex[secondTown + 1])
      while edgeIndex < edgeEnd:
        let packedEdgeValue = returnSame.packedEdge[edgeIndex]
        edgeIndex += 1
        let nextTown = int(packedEdgeValue and targetMask)
        let townFee = int32(visaFees[nextTown])
        var addedCost = int32(packedEdgeValue shr 6) + townFee
        if (paidMask and townBits[nextTown]) != 0:
          addedCost -= townFee
        let nextMask = paidMask or townBits[nextTown]
        let nextCost = currentCost + addedCost
        let nextIndex = int(pairBase[firstTown * townCount + nextTown]) + nextMask
        relaxState(int32(nextIndex), nextCost)
      if expandUp:
        edgeIndex = int(returnUp.startIndex[secondTown])
        let upEnd = int(returnUp.startIndex[secondTown + 1])
        while edgeIndex < upEnd:
          let packedEdgeValue = returnUp.packedEdge[edgeIndex]
          edgeIndex += 1
          let nextTown = int(packedEdgeValue and targetMask)
          let townFee = int32(visaFees[nextTown])
          var addedCost = int32(packedEdgeValue shr 6) + townFee
          var nextMask = if sameLevel: paidMask else: 0
          if levelOf[nextTown] >= levelOf[firstTown]:
            nextMask = nextMask or townBits[firstTown]
            if levelOf[nextTown] == levelOf[firstTown]:
              nextMask = nextMask or townBits[nextTown]
            if nextTown == firstTown:
              addedCost -= townFee
          else:
            nextMask = nextMask or townBits[nextTown]
          let nextCost = currentCost + addedCost
          let nextIndex = int(pairBase[firstTown * townCount + nextTown]) + nextMask
          relaxState(int32(nextIndex), nextCost)
```

The second hiker moves along a reversed road.
The same mask rules apply in this branch.
An empty queue with no goal yields `-1`.

**Dataset driver.** The loop parses one dataset and prints its answer.

```nim
while true:
  let townCount = nextInt(inputData, scanPos)
  let roadCount = nextInt(inputData, scanPos)
  if townCount == 0 and roadCount == 0:
    break
  var visaFees = newSeq[int](townCount)
  var altitudes = newSeq[int](townCount)
  altitudes[0] = 0
  altitudes[townCount - 1] = 1000
  for townIndex in 1 .. townCount - 2:
    visaFees[townIndex] = nextInt(inputData, scanPos)
    altitudes[townIndex] = nextInt(inputData, scanPos)
  var roads = newSeq[tuple[first: int, second: int, cost: int]]()
  for roadIndex in 0 .. roadCount - 1:
    let startingTown = nextInt(inputData, scanPos) - 1
    let endingTown = nextInt(inputData, scanPos) - 1
    let travelCost = nextInt(inputData, scanPos)
    roads.add (startingTown, endingTown, travelCost)
  let bestCost = solveDataset(townCount, visaFees, altitudes, roads)
  appendOutput($bestCost)
  appendOutput("\n")
stdout.write outputBuffer
outputBuffer.setLen 0
```

The sentinel ends the loop.
Town numbers shift to zero-based indexes.
Each dataset writes one line.

## Complexity

Each state stores two town positions and one ten-bit mask.

| phase | time | space |
|---|---|---|
| edge build | one pass over `m` roads | four flat edge lists |
| lower bound | `O(n³ + n·m)` | distance matrices and fee tables |
| search | one pop per settled state | distance table and heap |
| output | one line per dataset | block buffer |

| measure | Big O |
|---|---|
| time | `O(n² × 1024 × log states)` worst case |
| space | `O(n² × 1024)` |

Searching over every subset of visited towns would need `2^n` states and would not fit even for fifty towns.
The altitude limit reduces that set to ten bits per altitude group.
The lower bound skips states on typical inputs, and it is exact when both hikers stand on town `n`.
