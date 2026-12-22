# JTRIP — Johns Trip (SPOJ)

https://www.spoj.com/problems/JTRIP/

## Problem

Each input block describes an undirected town map of junctions connected by uniquely numbered two-way streets.
Find a closed route that starts at the smaller junction of the first street, crosses every street once, and ends where it started.
When several routes exist, return the one whose sequence of street numbers is lexicographically smallest (earliest in dictionary order).

Each block lists lines of three positive integers `x y z`, where `x` and `y` are junctions and `z` is the street number.
Two junctions may share multiple streets, and a street may connect a junction to itself.
A line `0 0` ends each block, and an empty block `0 0` ends the input.

For each block, print the street numbers separated by single spaces on one line, followed by a blank line.
If no valid route exists, print `Round trip does not exist.` followed by a blank line.

This table lists the stated constraints and judge limits.

| Item | Value |
| --- | --- |
| Streets `n` | `1` to `1994` (`n < 1995`) |
| Junctions `m` | `1` to `44` |
| Time limit | `1000` ms |
| Source limit | `50000` bytes |
| Memory limit | `1536` MB |

The statement guarantees that every street can be reached from every other street in a valid town.

Sample input:

```
1 2 1
2 3 2
3 1 6
1 2 5
2 3 3
3 1 4
0 0
1 2 1
2 3 2
1 3 3
2 4 4
0 0
0 0
```

Sample output:

```
1 2 3 5 4 6

Round trip does not exist.

```

## Idea

Imagine tracing loops on a map with chalk and tying side loops into your path when you run out of unused streets.
We store each junction's streets in ascending number order and run iterative Hierholzer's algorithm (a stack walk that records streets on backtrack).
Each street is bucketed once by number and scanned at most twice, keeping every block linear.

A naive backtracking search tries too many edge orders when junctions share parallel streets.
Recording streets in reverse backtrack order yields the lexicographically smallest route in one pass.

## Why It Works

1. An Eulerian circuit (closed walk using every edge once) exists when all degrees are even and edges stay connected.
2. A self-loop adds 2 to its junction's degree and appears once in that junction's list, so it is crossed once.
3. Unique street numbers below `1995` let a scan from `minStreet` to `maxStreet` fill sorted adjacency lists without sorting.
4. At junction `u`, pick the smallest unused street `e` leading to `v`.
5. If `u` stays connected to `startJunction` without `e`, backtrack records `e` last, so reversal places `e` first.
6. If `e` splits `u` from `startJunction`, the stack finishes the `v` side, then `e`, then the `u` side.
7. Reversing places the `u` side before `e` and the `v` side after `e`.
8. That order matches the unique valid bridge rule, so reversal always produces the smallest street sequence.
9. Checking `routeOrder.len == edgeCount` verifies that the circuit crossed every street in the block.
10. Stamping `blockStamp` marks present and used streets, resetting street state in constant time between blocks.

This table defines the main terms used by the solver.

| Term | Meaning |
| --- | --- |
| `startJunction` | Smaller endpoint of the first street in a block |
| `degreeCount` | Number of street ends touching each junction |
| `streetPresent` | Block stamp marking which street numbers appear |
| `streetUsed` | Block stamp marking which streets are already crossed |
| `nextEdgeIndex` | Per-junction cursor skipping scanned adjacency entries |
| `routeOrder` | Streets collected on backtrack, printed in reverse |

Each term corresponds directly to one array or variable in the program.

For the first sample block, `startJunction` is `1`, and every junction has degree `4`.
Scanning streets `1` through `6` fills these sorted adjacency lists of `(streetId, targetJunction)` pairs.

| Junction | Sorted streets |
| --- | --- |
| `1` | `(1, 2), (4, 3), (5, 2), (6, 3)` |
| `2` | `(1, 1), (2, 3), (3, 3), (5, 1)` |
| `3` | `(2, 2), (3, 2), (4, 1), (6, 1)` |

These sorted lists drive the stack walk step by step.

| Step | Action | Stack top junction | Street |
| --- | --- | --- | --- |
| 1 | Push | `2` | `1` |
| 2 | Push | `3` | `2` |
| 3 | Push | `2` | `3` |
| 4 | Push | `1` | `5` |
| 5 | Push | `3` | `4` |
| 6 | Push | `1` | `6` |
| 7 | Pop all | — | `6, 4, 5, 3, 2, 1` |

Reversing the popped list prints `1 2 3 5 4 6`.
In the second sample block, junctions `2` and `4` have odd degrees (`3` and `1`), so the program prints `Round trip does not exist.`.

## Code

This block defines the buffer size, initial table capacities, and adjacency entry type.

```nim
const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  initialJunctionCap = 64
  initialStreetCap = 2048
  impossibleMessage = "Round trip does not exist.\n\n"

type
  EdgeLink = object
    targetJunction: int
    streetId: int
```

Naming capacities and the failure string keeps every array size and output byte consistent.
The `EdgeLink` pair stores only the neighbor and street number for tight memory layout.

This block parses the next non-negative integer from the buffered input string.

```nim
proc readNextInt(inputData: string; scanPos: var int; value: var int): bool {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen and int(inputData[scanPos]) <= 32:
    inc scanPos
  if scanPos >= totalLen:
    return false
  var parsed = 0
  while scanPos < totalLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    parsed = parsed * 10 + (int(ch) - firstDigitValue)
    inc scanPos
  value = parsed
  true
```

Skipping all ASCII bytes up to `32` handles spaces, tabs, blank lines, and Windows line endings.
Because all inputs are non-negative, the scanner avoids sign branching and per-token allocations.

This block reads one block of streets, updates junction degrees, and grows tables if needed.

```nim
    inc blockStamp
    let startJunction = if curFirst < curSecond: curFirst else: curSecond
    var edgeCount = 0
    var maxJunction = 0
    var minStreet = high(int)
    var maxStreet = 0

    while true:
      var streetId = 0
      if not readNextInt(inputData, scanPos, streetId):
        break

      let neededJunction = if curFirst > curSecond: curFirst else: curSecond
      if neededJunction >= junctionCap:
        var nextCap = junctionCap
        while nextCap <= neededJunction:
          nextCap = nextCap * 2
        degreeCount.setLen(nextCap)
        nextEdgeIndex.setLen(nextCap)
        adjLists.setLen(nextCap)
        junctionCap = nextCap

      if streetId >= streetCap:
        var nextCap = streetCap
        while nextCap <= streetId:
          nextCap = nextCap * 2
        streetFirst.setLen(nextCap)
        streetSecond.setLen(nextCap)
        streetPresent.setLen(nextCap)
        streetUsed.setLen(nextCap)
        streetCap = nextCap

      streetFirst[streetId] = curFirst
      streetSecond[streetId] = curSecond
      streetPresent[streetId] = blockStamp
      inc edgeCount

      if neededJunction > maxJunction:
        maxJunction = neededJunction
      if streetId < minStreet:
        minStreet = streetId
      if streetId > maxStreet:
        maxStreet = streetId

      if curFirst == curSecond:
        degreeCount[curFirst] += 2
      else:
        inc degreeCount[curFirst]
        inc degreeCount[curSecond]

      if not readNextInt(inputData, scanPos, curFirst):
        break
      if not readNextInt(inputData, scanPos, curSecond):
        break
      if curFirst == 0 and curSecond == 0:
        break
```

Stamping `streetPresent[streetId]` avoids clearing the whole street array after every block.
Doubling capacities handles values above the default bounds safely while keeping typical runs allocation-free.

This block verifies degree parity, builds sorted adjacency lists, and runs iterative Hierholzer's walk.

```nim
    var allEven = true
    for junction in 1 .. maxJunction:
      if (degreeCount[junction] and 1) != 0:
        allEven = false
        break

    routeOrder.setLen(0)
    if allEven and edgeCount > 0:
      for streetId in minStreet .. maxStreet:
        if streetPresent[streetId] == blockStamp:
          let endpointA = streetFirst[streetId]
          let endpointB = streetSecond[streetId]
          adjLists[endpointA].add(EdgeLink(targetJunction: endpointB, streetId: streetId))
          if endpointA != endpointB:
            adjLists[endpointB].add(EdgeLink(targetJunction: endpointA, streetId: streetId))

      nodeStack.setLen(0)
      edgeStack.setLen(0)
      nodeStack.add(startJunction)
      edgeStack.add(0)

      while nodeStack.len > 0:
        let currentNode = nodeStack[nodeStack.len - 1]
        var listIndex = nextEdgeIndex[currentNode]
        let listLen = adjLists[currentNode].len
        var advanced = false
        while listIndex < listLen:
          let edge = adjLists[currentNode][listIndex]
          inc listIndex
          if streetUsed[edge.streetId] != blockStamp:
            streetUsed[edge.streetId] = blockStamp
            nextEdgeIndex[currentNode] = listIndex
            nodeStack.add(edge.targetJunction)
            edgeStack.add(edge.streetId)
            advanced = true
            break
        if not advanced:
          nextEdgeIndex[currentNode] = listIndex
          nodeStack.setLen(nodeStack.len - 1)
          let enteredStreet = edgeStack[edgeStack.len - 1]
          edgeStack.setLen(edgeStack.len - 1)
          if enteredStreet != 0:
            routeOrder.add(enteredStreet)
```

Inserting streets from `minStreet` to `maxStreet` keeps each adjacency list sorted in `O(maxStreet)` time.
Self-loops are inserted once because `endpointA != endpointB` prevents duplicate copies.
The `nextEdgeIndex` cursor guarantees each adjacency entry is examined once, avoiding quadratic rescanning.

This block emits the route or failure line, clears per-junction arrays, and flushes output in chunks.

```nim
    if allEven and routeOrder.len == edgeCount:
      var pos = routeOrder.len - 1
      while pos >= 0:
        outputBuffer.add($routeOrder[pos])
        if pos > 0:
          outputBuffer.add(' ')
        dec pos
      outputBuffer.add('\n')
      outputBuffer.add('\n')
    else:
      outputBuffer.add(impossibleMessage)

    for junction in 1 .. maxJunction:
      degreeCount[junction] = 0
      nextEdgeIndex[junction] = 0
      adjLists[junction].setLen(0)

    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
```

Printing `routeOrder` backward restores the forward traversal order with no trailing space.
Flushing every `262144` bytes keeps output memory bounded across large multi-block files.

## Complexity

Let `n` be the number of streets in a block, `m` be the highest junction number, and `S` be `maxStreet - minStreet + 1`.

This table lists time and space costs for each phase of one block.

| Phase | Time | Space |
| --- | --- | --- |
| Read block and count degrees | `O(n)` | `O(m + maxStreet)` |
| Bucket streets into adjacency lists | `O(S + n)` | `O(n)` |
| Iterative Hierholzer walk | `O(n)` | `O(n + m)` |
| Buffer formatted output | `O(n)` | `O(flushBlockBytes)` |
| Total per block | `O(n + m + S)` | `O(n + m + maxStreet + flushBlockBytes)` |

For comparison, Fleury's algorithm checks whether each candidate street is a bridge, costing `O(n * m)` per block or worse.
This program stays linear in the input size and street range per block.
