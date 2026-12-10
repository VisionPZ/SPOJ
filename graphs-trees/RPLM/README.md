# RPLM — Mountain Cave (SPOJ)
<https://www.spoj.com/problems/RPLM/>

## Problem

Reach the last room from room 0 as early as possible, and among equal arrival times with the shortest travel distance. Tunnels open only during a time window, and hammers can break through blocked tunnels.

Input starts with the case count. Each case gives V, E, and M, then E tunnel records with origin, destination, opening, collapse, distance, and travel time. Print `Scenario #i: T D`, or `Scenario #i: -1` when the last room is unreachable.

| Constraint | Value |
| --- | --- |
| Cases T | 1 to 10 |
| Rooms V | 2 to 100 |
| Tunnels E | 1 to 1000 |
| Hammers M | 0 to 50 |
| Tunnel distance | at most 10 |
| Window times | 1 to 100000 |
| Judge time | 1000 ms |
| Judge memory | 1536 MB |

The sample input and its expected output follow byte for byte.

```
4
6 6 2
0 1 1 18 3 3
0 2 1 12 4 4
0 4 1 3 5 5
2 3 1 8 2 2
3 4 1 5 3 3
4 5 5 20 1 1
6 6 1
0 1 1 18 3 3
0 2 1 12 4 4
0 4 1 3 5 5
2 3 1 8 2 2
3 4 1 5 3 3
4 5 5 20 1 1
6 6 0
0 1 1 18 3 3
0 2 1 12 4 4
0 4 1 3 5 5
2 3 1 8 2 2
3 4 8 25 3 3
4 5 5 20 1 1
3 3 0
0 1 0 5 4 4
1 2 0 5 2 2
0 2 0 5 6 6
```

```
Scenario #1: 6 6
Scenario #2: 7 6
Scenario #3: 12 10
Scenario #4: -1
```

## Idea

Solve the two objectives in two Dijkstra passes over `(room, hammersUsed)`. Waiting for a tunnel to open collapses different earlier arrival times onto the same opening time, so a path that arrives later at an intermediate room with a shorter distance can still tie for the earliest finish with a shorter total distance. A single Dijkstra minimizing `(time, distance)` discards that later shorter path. Instead, the first pass finds the exact earliest arrival time `foundTime` (where arriving earlier always dominates because waiting is free). The second pass orders the heap by `(distance, time)` with `time <= foundTime` and keeps only strictly improving arrival times per `(room, hammersUsed)` state.

## Why It Works

1. A tunnel entered before its opening time needs one hammer to break in; waiting until the opening time avoids that hammer.
2. A crossing that ends after the collapse time needs one more hammer; a tunnel entered after its collapse time needs one hammer to clear the pile.
3. Because waiting in a room costs zero distance and zero hammers, arriving earlier at `(room, hammersUsed)` always dominates for minimum finish time.
4. Phase 1 runs Dijkstra on arrival time alone to find `foundTime`.
5. Phase 2 pops states in non-decreasing distance order, discarding any arrival `>= settledTime[state]` (dominated in both distance and time) and pruning arrivals above `foundTime`.
6. The first pop of room `V - 1` in Phase 2 has the exact minimum distance among all routes finishing at `foundTime`.

| Term | Meaning |
| --- | --- |
| `bestTimes` | earliest arrival for each `(room, hammersUsed)` in Phase 1 |
| `settledTime` | best arrival time already expanded at a smaller or equal distance in Phase 2 |
| `heapPrimary` | priority queue primary key (time in Phase 1, distance in Phase 2) |
| `foundTime` | exact minimum arrival time at room `V - 1` |

A script-generated check uses the first sample case. Tunnel 0-4 is free from time 1 to 3 and takes 5 time units. Waiting until time 1 lands at time 6, so one hammer covers the collapse. Breaking in at time 0 lands at time 5 but needs two hammers: one to enter and one for the collapse. With two hammers, the second option wins. Tunnel 4-5 then runs from time 5 to 6, giving arrival 6 and distance 6.

## Code

**Types and scanner.** One tunnel record keeps all six input fields, loaded in bulk from stdin.

```nim
const flushBlockBytes = 1 shl 17
const infiniteCost = high(int64) div 4

type
  Tunnel = object
    destination: int
    openingTime: int
    collapseTime: int
    tunnelLength: int
    travelTime: int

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

Every input number is nonnegative.
The tunnel object mirrors one input record.
The output buffer flushes in fixed blocks.

**Priority queue.** Four parallel arrays store one heap entry each, ordered by primary then secondary key.

```nim
var heapPrimary = newSeq[int64]()
var heapSecondary = newSeq[int64]()
var heapRoom = newSeq[int]()
var heapUsed = newSeq[int]()

proc swapHeapEntries(firstIndex: int, secondIndex: int) =
  swap heapPrimary[firstIndex], heapPrimary[secondIndex]
  swap heapSecondary[firstIndex], heapSecondary[secondIndex]
  swap heapRoom[firstIndex], heapRoom[secondIndex]
  swap heapUsed[firstIndex], heapUsed[secondIndex]

proc precedes(firstIndex: int, secondIndex: int): bool =
  if heapPrimary[firstIndex] != heapPrimary[secondIndex]:
    return heapPrimary[firstIndex] < heapPrimary[secondIndex]
  return heapSecondary[firstIndex] < heapSecondary[secondIndex]

proc heapPush(primaryValue: int64, secondaryValue: int64, roomIndex: int, hammerCount: int) =
  heapPrimary.add primaryValue
  heapSecondary.add secondaryValue
  heapRoom.add roomIndex
  heapUsed.add hammerCount
  var childIndex = heapPrimary.len - 1
  while childIndex > 0:
    let parentIndex = (childIndex - 1) div 2
    if precedes(childIndex, parentIndex):
      swapHeapEntries(childIndex, parentIndex)
      childIndex = parentIndex
    else:
      break

proc heapPop(primaryResult: var int64, secondaryResult: var int64, roomResult: var int, usedResult: var int) =
  primaryResult = heapPrimary[0]
  secondaryResult = heapSecondary[0]
  roomResult = heapRoom[0]
  usedResult = heapUsed[0]
  let finalIndex = heapPrimary.len - 1
  if finalIndex > 0:
    swapHeapEntries(0, finalIndex)
  heapPrimary.setLen finalIndex
  heapSecondary.setLen finalIndex
  heapRoom.setLen finalIndex
  heapUsed.setLen finalIndex
  var parentIndex = 0
  while true:
    let leftChild = parentIndex * 2 + 1
    if leftChild >= heapPrimary.len:
      break
    let rightChild = leftChild + 1
    var smallerChild = leftChild
    if rightChild < heapPrimary.len and precedes(rightChild, leftChild):
      smallerChild = rightChild
    if precedes(smallerChild, parentIndex):
      swapHeapEntries(parentIndex, smallerChild)
      parentIndex = smallerChild
    else:
      break

proc clearHeap() =
  heapPrimary.setLen 0
  heapSecondary.setLen 0
  heapRoom.setLen 0
  heapUsed.setLen 0
```

The same binary heap serves both phases: Phase 1 minimizes time and Phase 2 minimizes distance with time as tie-breaker.

**Two-phase solver.** Phase 1 locks in `foundTime`, and Phase 2 minimizes distance under that deadline.

```nim
let caseTotal = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseTotal - 1:
  let roomCount = nextInt(inputData, scanPos)
  let tunnelCount = nextInt(inputData, scanPos)
  let hammerSupply = nextInt(inputData, scanPos)
  var adjacency = newSeq[seq[Tunnel]](roomCount)
  for tunnelIndex in 0 .. tunnelCount - 1:
    let originRoom = nextInt(inputData, scanPos)
    let targetRoom = nextInt(inputData, scanPos)
    let openingTime = nextInt(inputData, scanPos)
    let collapseTime = nextInt(inputData, scanPos)
    let tunnelLength = nextInt(inputData, scanPos)
    let travelTime = nextInt(inputData, scanPos)
    adjacency[originRoom].add Tunnel(destination: targetRoom, openingTime: openingTime, collapseTime: collapseTime, tunnelLength: tunnelLength, travelTime: travelTime)
    adjacency[targetRoom].add Tunnel(destination: originRoom, openingTime: openingTime, collapseTime: collapseTime, tunnelLength: tunnelLength, travelTime: travelTime)
  let stateWidth = hammerSupply + 1
  let stateTotal = roomCount * stateWidth
  var bestTimes = newSeq[int64](stateTotal)
  for stateIndex in 0 .. stateTotal - 1:
    bestTimes[stateIndex] = infiniteCost
  bestTimes[0] = 0
  clearHeap()
  heapPush(0, 0, 0, 0)
  var foundTime = int64(-1)
  while heapPrimary.len > 0:
    var currentTime: int64 = 0
    var unusedSecondary: int64 = 0
    var currentRoom = 0
    var currentUsed = 0
    heapPop(currentTime, unusedSecondary, currentRoom, currentUsed)
    let currentState = currentRoom * stateWidth + currentUsed
    if currentTime != bestTimes[currentState]:
      continue
    if currentRoom == roomCount - 1:
      foundTime = currentTime
      break
    for tunnelPosition in 0 .. adjacency[currentRoom].len - 1:
      let tunnel = adjacency[currentRoom][tunnelPosition]
      if currentTime < int64(tunnel.openingTime):
        let waitingArrival = int64(tunnel.openingTime) + int64(tunnel.travelTime)
        let waitingNeed = if waitingArrival > int64(tunnel.collapseTime): 1 else: 0
        let waitingUsed = currentUsed + waitingNeed
        if waitingUsed <= hammerSupply:
          let waitingState = tunnel.destination * stateWidth + waitingUsed
          if waitingArrival < bestTimes[waitingState]:
            bestTimes[waitingState] = waitingArrival
            heapPush(waitingArrival, 0, tunnel.destination, waitingUsed)
        let directArrival = currentTime + int64(tunnel.travelTime)
        let directNeed = if directArrival > int64(tunnel.collapseTime): 2 else: 1
        let directUsed = currentUsed + directNeed
        if directUsed <= hammerSupply:
          let directState = tunnel.destination * stateWidth + directUsed
          if directArrival < bestTimes[directState]:
            bestTimes[directState] = directArrival
            heapPush(directArrival, 0, tunnel.destination, directUsed)
      elif currentTime <= int64(tunnel.collapseTime):
        let directArrival = currentTime + int64(tunnel.travelTime)
        let directNeed = if directArrival > int64(tunnel.collapseTime): 1 else: 0
        let directUsed = currentUsed + directNeed
        if directUsed <= hammerSupply:
          let directState = tunnel.destination * stateWidth + directUsed
          if directArrival < bestTimes[directState]:
            bestTimes[directState] = directArrival
            heapPush(directArrival, 0, tunnel.destination, directUsed)
      else:
        let directArrival = currentTime + int64(tunnel.travelTime)
        let directUsed = currentUsed + 1
        if directUsed <= hammerSupply:
          let directState = tunnel.destination * stateWidth + directUsed
          if directArrival < bestTimes[directState]:
            bestTimes[directState] = directArrival
            heapPush(directArrival, 0, tunnel.destination, directUsed)

  var foundDistance = int64(-1)
  if foundTime >= 0:
    var settledTime = newSeq[int64](stateTotal)
    for stateIndex in 0 .. stateTotal - 1:
      settledTime[stateIndex] = infiniteCost
    clearHeap()
    heapPush(0, 0, 0, 0)
    while heapPrimary.len > 0:
      var currentDistance: int64 = 0
      var currentTime: int64 = 0
      var currentRoom = 0
      var currentUsed = 0
      heapPop(currentDistance, currentTime, currentRoom, currentUsed)
      let currentState = currentRoom * stateWidth + currentUsed
      if currentTime >= settledTime[currentState]:
        continue
      settledTime[currentState] = currentTime
      if currentRoom == roomCount - 1:
        foundDistance = currentDistance
        break
      for tunnelPosition in 0 .. adjacency[currentRoom].len - 1:
        let tunnel = adjacency[currentRoom][tunnelPosition]
        let nextDistance = currentDistance + int64(tunnel.tunnelLength)
        if currentTime < int64(tunnel.openingTime):
          let waitingArrival = int64(tunnel.openingTime) + int64(tunnel.travelTime)
          let waitingNeed = if waitingArrival > int64(tunnel.collapseTime): 1 else: 0
          let waitingUsed = currentUsed + waitingNeed
          if waitingUsed <= hammerSupply and waitingArrival <= foundTime:
            let waitingState = tunnel.destination * stateWidth + waitingUsed
            if waitingArrival < settledTime[waitingState]:
              heapPush(nextDistance, waitingArrival, tunnel.destination, waitingUsed)
          let directArrival = currentTime + int64(tunnel.travelTime)
          let directNeed = if directArrival > int64(tunnel.collapseTime): 2 else: 1
          let directUsed = currentUsed + directNeed
          if directUsed <= hammerSupply and directArrival <= foundTime:
            let directState = tunnel.destination * stateWidth + directUsed
            if directArrival < settledTime[directState]:
              heapPush(nextDistance, directArrival, tunnel.destination, directUsed)
        elif currentTime <= int64(tunnel.collapseTime):
          let directArrival = currentTime + int64(tunnel.travelTime)
          let directNeed = if directArrival > int64(tunnel.collapseTime): 1 else: 0
          let directUsed = currentUsed + directNeed
          if directUsed <= hammerSupply and directArrival <= foundTime:
            let directState = tunnel.destination * stateWidth + directUsed
            if directArrival < settledTime[directState]:
              heapPush(nextDistance, directArrival, tunnel.destination, directUsed)
        else:
          let directArrival = currentTime + int64(tunnel.travelTime)
          let directUsed = currentUsed + 1
          if directUsed <= hammerSupply and directArrival <= foundTime:
            let directState = tunnel.destination * stateWidth + directUsed
            if directArrival < settledTime[directState]:
              heapPush(nextDistance, directArrival, tunnel.destination, directUsed)

  appendOutput("Scenario #" & $(caseIndex + 1) & ": ")
  if foundTime < 0:
    appendOutput("-1")
  else:
    appendOutput($foundTime & " " & $foundDistance)
  appendOutput("\n")
stdout.write outputBuffer
outputBuffer.setLen 0
```

Tunnels are stored in both directions.
Both waiting and breaking in are evaluated whenever `currentTime < openingTime`.
Phase 2 prunes any branch that cannot finish within `foundTime` or is dominated by a previously settled state.

## Complexity

Phase 1 settles each `(room, hammersUsed)` state once; Phase 2 expands only strictly Pareto-improving `(distance, time)` pairs bounded by `foundTime`.

| Phase | Time | Space |
| --- | --- | --- |
| Input read | one pass over E tunnel records | one input string |
| Phase 1 Dijkstra | heap over V times M+1 states | `bestTimes` array |
| Phase 2 Dijkstra | Pareto-pruned heap over distance and time | `settledTime` array and heap |
| Output | one line per case | one output buffer |

| Measure | Big O |
| --- | --- |
| Time per case | O(E M log(V M)) for Phase 1, Pareto-bounded for Phase 2 |
| Space | O(V M) |

Separating minimum arrival time from minimum distance avoids the waiting-collapse pitfall while staying well inside the one-second limit.
