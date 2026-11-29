# AROAD — Another Road Problem (SPOJ)

<https://www.spoj.com/problems/AROAD/>

## Problem

Build the cheapest road network connecting every city to the capital, using at most `d` roads at the capital. Report `NONE` when no such network exists.

Input starts with the number of test cases. Each test case gives `n`, `m`, `d`, then `m` triples `x y cost` for possible roads. Output one cost per test case, or `NONE`.

| Item | Bound |
|---|---|
| Test cases `c` | 1 to 40 |
| Cities `n` | 1 to 1000 |
| Roads `m` | 0 to 100 000 |
| Capital degree `d` | 0 to 100 |
| Road cost | 0 to 10 000 |
| Judge limit | 0.826 s |

The number of road choices drives the design, not the city count.

The sample case:

```
4
4 5 0
1 2 1
1 3 1
1 4 2
2 3 2
3 4 1000

4 5 1
1 2 1
1 3 1
1 4 2
2 3 2
3 4 1000

4 5 2
1 2 1
1 3 1
1 4 2
2 3 2
3 4 1000

4 5 3
1 2 1
1 3 1
1 4 2
2 3 2
3 4 1000
```

```
NONE
1003
5
4
```

## Idea

Pick the capital roads first. After removing the capital, the remaining roads form a forest, and each piece needs exactly one capital road.

Think of a tree as a cake. Each cut removes one connecting edge, and each resulting piece must carry one candle, here a capital road. Kruskal builds the cheapest forest, then a knapsack DP chooses cuts and candles.

The DP costs `O(d²)` per forest edge. Enumeration of spanning trees costs exponential time, so it cannot handle large graphs. Takeaway: the degree limit becomes a small knapsack budget on a tree.

## Why It Works

Four facts prove the method.

1. Deleting the capital from any valid network leaves a forest. Each tree in that forest touches the capital through exactly one road.
2. Any cheapest such forest sits inside a minimum spanning forest of the graph without the capital. Replacing a forest edge by a lighter edge across its cut preserves the partition.
3. Cutting one forest edge saves its weight, but both new pieces need a capital road. The DP tracks whether the piece containing the current node already has one.
4. The global knapsack sums the pieces across forest trees and stops at `d` capital roads.

The values below come from the sample:

| Term | Meaning | Sample value |
|---|---|---|
| `spanningCost` | cheapest forest without the capital | 2 + 1000 = 1002 |
| `rootCost[neighborCity]` | cheapest capital road to a city | 1 for city 2 |
| `rootCost[neighborCity]` | cheapest capital road to city 4 | 2 |
| `cutWeight` | saving when city 4 gets its own road | 1000 |
| answer for `d = 2` | 1002 − 1000 + 2 | 5 |

For `d = 1`, no cut is allowed: 1002 + 1 = 1003. For `d = 3`, cut `2 3` too: 1003 − 2 + 1 = 4.

The DP state for each node counts pieces in its subtree:

| State | Meaning |
|---|---|
| `dpEmpty` | open piece has no capital road yet |
| `dpRooted` | open piece already has one |
| `cutWeight` | saved weight when an edge is cut |
| `globalBest` | best cost for a given number of capital roads |

Keeping the open piece separate lets a child inherit a capital road later.

## Code

**Types and helpers.** Constants, edge layout, and the two scanners.

```nim
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const impossibleCost = 1000000000

type RoadEdge = object
  edgeFrom: int
  edgeTo: int
  edgeWeight: int
  touchesCapital: bool
```

The sentinel stays above every legal cost. `touchesCapital` avoids rechecking endpoints during Kruskal.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos += 1
  return value

proc appendOutput(outputBuffer: var string, text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

`scanPos` walks one input buffer. Output flushes only at 256 KiB blocks.

**Edge sorting.** Bottom-up merge sort on road weight.

```nim
proc mergeEdges(edges: var seq[RoadEdge], buffer: var seq[RoadEdge], leftStart, middlePos, rightEnd: int) =
  var leftPos = leftStart
  var rightPos = middlePos
  var writePos = leftStart
  while leftPos < middlePos and rightPos < rightEnd:
    if edges[leftPos].edgeWeight <= edges[rightPos].edgeWeight:
      buffer[writePos] = edges[leftPos]
      leftPos += 1
    else:
      buffer[writePos] = edges[rightPos]
      rightPos += 1
    writePos += 1
  while leftPos < middlePos:
    buffer[writePos] = edges[leftPos]
    leftPos += 1
    writePos += 1
  while rightPos < rightEnd:
    buffer[writePos] = edges[rightPos]
    rightPos += 1
    writePos += 1

proc sortEdges(edges: var seq[RoadEdge]) =
  if edges.len < 2: return
  var buffer = newSeq[RoadEdge](edges.len)
  var blockSize = 1
  while blockSize < edges.len:
    var leftStart = 0
    while leftStart + blockSize < edges.len:
      let middlePos = leftStart + blockSize
      let rightEnd = min(leftStart + 2 * blockSize, edges.len)
      mergeEdges(edges, buffer, leftStart, middlePos, rightEnd)
      leftStart = leftStart + 2 * blockSize
    while leftStart < edges.len:
      buffer[leftStart] = edges[leftStart]
      leftStart += 1
    swap edges, buffer
    blockSize = blockSize * 2
```

One buffer is reused. The tail copy keeps the last run intact after each pass.

**Disjoint sets.** Path-halving finds the component of a city.

```nim
proc findRoot(parents: var seq[int], node: int): int =
  var current = node
  while parents[current] != current:
    parents[current] = parents[parents[current]]
    current = parents[current]
  return current
```

Kruskal rejects an edge when both endpoints already share a root.

**Forest build.** Capital roads set `rootCost`; other roads build the forest.

```nim
  var roadEdges = newSeq[RoadEdge](roadCount)
  for roadIndex in 0..<roadCount:
    let endpointA = nextInt(inputData, scanPos)
    let endpointB = nextInt(inputData, scanPos)
    let roadWeight = nextInt(inputData, scanPos)
    roadEdges[roadIndex].edgeFrom = endpointA
    roadEdges[roadIndex].edgeTo = endpointB
    roadEdges[roadIndex].edgeWeight = roadWeight
    roadEdges[roadIndex].touchesCapital = endpointA == 1 or endpointB == 1
  sortEdges(roadEdges)

  var parents = newSeq[int](cityCount + 1)
  for city in 1..cityCount: parents[city] = city
  var rootCost = newSeq[int](cityCount + 1)
  for city in 1..cityCount: rootCost[city] = impossibleCost
  var headNode = newSeq[int](cityCount + 1)
  for city in 1..cityCount: headNode[city] = -1
  var treeNeighbor = newSeq[int](2 * cityCount)
  var treeWeight = newSeq[int](2 * cityCount)
  var treeNext = newSeq[int](2 * cityCount)
  var treeCursor = 0
  var spanningCost = 0
```

The flat adjacency arrays avoid one object per edge inside the DP.

```nim
  for roadEdge in roadEdges:
    if roadEdge.edgeFrom == roadEdge.edgeTo: continue
    if roadEdge.touchesCapital:
      let neighborCity = if roadEdge.edgeFrom == 1: roadEdge.edgeTo else: roadEdge.edgeFrom
      if roadEdge.edgeWeight < rootCost[neighborCity]: rootCost[neighborCity] = roadEdge.edgeWeight
    else:
      let rootA = findRoot(parents, roadEdge.edgeFrom)
      let rootB = findRoot(parents, roadEdge.edgeTo)
      if rootA != rootB:
        parents[rootA] = rootB
        spanningCost += roadEdge.edgeWeight
        treeNeighbor[treeCursor] = roadEdge.edgeTo
        treeWeight[treeCursor] = roadEdge.edgeWeight
        treeNext[treeCursor] = headNode[roadEdge.edgeFrom]
        headNode[roadEdge.edgeFrom] = treeCursor
        treeCursor += 1
        treeNeighbor[treeCursor] = roadEdge.edgeFrom
        treeWeight[treeCursor] = roadEdge.edgeWeight
        treeNext[treeCursor] = headNode[roadEdge.edgeTo]
        headNode[roadEdge.edgeTo] = treeCursor
        treeCursor += 1
```

A self-loop is ignored. Each accepted edge is stored in both directions.

**Tree knapsack.** One child edge either stays or is cut.

```nim
          for usedHere in 1..maxTerminals:
            let baseEmpty = dpEmpty[baseIndex + usedHere]
            let baseRooted = dpRooted[baseIndex + usedHere]
            if baseEmpty >= impossibleCost and baseRooted >= impossibleCost: continue
            for usedChild in 1..maxTerminals:
              let mergedCount = usedHere + usedChild - 1
              if mergedCount > maxTerminals: break
              let childEmpty = dpEmpty[childBase + usedChild]
              let childRooted = dpRooted[childBase + usedChild]
              if childEmpty < impossibleCost:
                if baseEmpty < impossibleCost and baseEmpty + childEmpty < nextEmpty[mergedCount]:
                  nextEmpty[mergedCount] = baseEmpty + childEmpty
                if baseRooted < impossibleCost and baseRooted + childEmpty < nextRooted[mergedCount]:
                  nextRooted[mergedCount] = baseRooted + childEmpty
              if childRooted < impossibleCost:
                if baseEmpty < impossibleCost:
                  if baseEmpty + childRooted < nextRooted[mergedCount]:
                    nextRooted[mergedCount] = baseEmpty + childRooted
                  if usedHere + usedChild <= maxTerminals and baseEmpty + childRooted - cutWeight < nextEmpty[usedHere + usedChild]:
                    nextEmpty[usedHere + usedChild] = baseEmpty + childRooted - cutWeight
                if baseRooted < impossibleCost:
                  if baseRooted + childRooted < nextRooted[mergedCount]:
                    nextRooted[mergedCount] = baseRooted + childRooted
                  if usedHere + usedChild <= maxTerminals and baseRooted + childRooted - cutWeight < nextRooted[usedHere + usedChild]:
                    nextRooted[usedHere + usedChild] = baseRooted + childRooted - cutWeight
```

Keeping merges two open pieces into one. Cutting adds a separate piece and saves `cutWeight`.

**Answer.** Combine forest trees, then emit one line per case.

```nim
  var bestExtra = impossibleCost
  for usedSoFar in 0..capitalLimit:
    if globalBest[usedSoFar] < bestExtra: bestExtra = globalBest[usedSoFar]
  if bestExtra >= impossibleCost: return "NONE"
  return $(spanningCost + bestExtra)
```

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'
var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
var outputBuffer = ""
for caseIndex in 0..<caseCount:
  let cityCount = nextInt(inputData, scanPos)
  let roadCount = nextInt(inputData, scanPos)
  let capitalLimit = nextInt(inputData, scanPos)
  appendOutput(outputBuffer, solveCase(cityCount, roadCount, capitalLimit, scanPos, inputData))
  outputBuffer.add '\n'
stdout.write outputBuffer
```

Input is read once; the tail write covers the last line.

## Complexity

The costs below exclude input parsing.

| Phase | Time | Space |
|---|---|---|
| Sort roads | O(m log m) | m edges |
| Kruskal forest | O(m α(n)) | n plus m |
| Tree knapsack | O(n d²) | n d |
| Combine trees | O(c d²) | d |
| Output | one write per block | 256 KiB |

Sorting dominates for sparse graphs; the knapsack dominates dense ones.

| Measure | Big O |
|---|---|
| Time | O(m log m + n d²) per case |
| Space | O(m + n d) |

Enumerating spanning trees costs exponential time. The knapsack replaces that search with bounded polynomial work.
