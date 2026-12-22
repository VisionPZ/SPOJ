# NWERC11F — Pool construction (SPOJ)

https://www.spoj.com/problems/NWERC11F/

## Problem

You start with a rectangular grid of grass (`#`) and hole (`.`) patches. You can flip any patch for a fixed cost, and each grass-hole edge needs a fence.

All border patches must end as grass. Find the lowest total cost.

### Input

- The first line holds the test case count, at most 100.
- Each case starts with two integers `w` and `h` (`2 <= w, h <= 50`), the grid width and height.
- The next line holds three integers `d`, `f`, and `b` (`1 <= d, f, b <= 10000`), the dig, fill, and boundary costs.
- The next `h` lines hold `w` characters each, either `.` (hole) or `#` (grass).

### Output

- Print one line per test case with the minimum total cost.

This table lists the stated limits and judge constraints.

| Parameter | Limit |
|---|---|
| Test cases | `<= 100` |
| Grid size (`w`, `h`) | `2 .. 50` |
| Costs (`d`, `f`, `b`) | `1 .. 10000` |
| Time limit | `2.222 s` |
| Memory limit | `1536 MB` |
| Source cap | `50000 B` |

A grid at the maximum size has at most 2304 interior patches.

### Sample

Input:

```text
3
3 3
5 5 1
#.#
#.#
###
5 4
1 8 1
#..##
##.##
#.#.#
#####
2 2
27 11 11
#.
.#
```

Output:

```text
9
27
22
```

## Idea

Picture splitting a room into dry and wet sides using the cheapest tape. Model the grid as a flow network where source (`S`) means grass and sink (`T`) means hole. Dinic's maximum-flow algorithm finds the minimum `S`-`T` cut, which pays every cost at once.

Every border patch is fixed to grass, so only interior patches become graph nodes. Each interior edge has capacity `b` in both directions, and each border neighbor adds `b` to the cost of making that patch a hole. Checking all `2^(2304)` assignments is impossible, while Dinic's algorithm solves a 2306-node planar grid graph quickly.

That minimum-cut reduction turns a global layout choice into one standard flow run per test case.

## Why It Works

1. Every border patch must end as grass, so any border `.` patch adds a forced fill cost `f` to `baseCost`.
2. When `w <= 2` or `h <= 2`, no interior patch exists, so `baseCost` is the final answer.
3. For each interior patch `u`, assign `u` to the `S` side for grass or the `T` side for hole.
4. Edge `S -> u` is cut when `u` ends as a hole. It holds `holePenalty`: `d` for initial `#`, plus `b` per adjacent border patch.
5. Edge `u -> T` is cut when `u` ends as grass. It holds `grassPenalty`: `f` for initial `.`.
6. Subtracting `sharedCost = min(holePenalty, grassPenalty)` from both sides preserves every cut cost. Adding `sharedCost` to `baseCost` leaves at most one terminal edge per node.
7. An undirected edge `(u, v)` has capacity `b` both ways. It adds `b` when `u` and `v` differ, and `0` when they match.
8. By the max-flow min-cut theorem, the maximum flow from `S` to `T` equals the minimum remaining cost across all valid layouts.

This table summarizes every term in the cost model.

| Term | Condition | Edge or accumulator |
|---|---|---|
| Border hole fill | Border cell starts as `.` | `baseCost += f` |
| Dig interior grass | Interior `#` ends as hole | `holePenalty += d` |
| Fill interior hole | Interior `.` ends as grass | `grassPenalty += f` |
| Border wall | Interior cell ends as hole | `holePenalty += b` per border side |
| Shared terminal cost | Both penalties positive | `sharedCost = min(holePenalty, grassPenalty)` added to `baseCost` |
| Interior wall | Adjacent interior cells differ | Undirected `(u, v)` with capacity `b` each way |

Every valid layout corresponds one-to-one with an `S`-`T` cut whose weight plus `baseCost` equals the exact layout cost.

### Worked Example

Consider the second sample case: `w = 5`, `h = 4`, `d = 1`, `f = 8`, `b = 1`:

```text
#..##
##.##
#.#.#
#####
```

Two border holes at `(0, 1)` and `(0, 2)` add `2 * 8 = 16` to `baseCost`. The six interior patches build the flow network below.

| Cell | Initial | Border sides | `holePenalty` | `grassPenalty` | `sharedCost` | Residual terminal edge |
|---|---|---|---|---|---|---|
| `(1, 1)` | `#` | 2 | 3 | 0 | 0 | `S -> (1,1)` cap `3` |
| `(1, 2)` | `.` | 1 | 1 | 8 | 1 | `(1,2) -> T` cap `7` |
| `(1, 3)` | `#` | 2 | 3 | 0 | 0 | `S -> (1,3)` cap `3` |
| `(2, 1)` | `.` | 2 | 2 | 8 | 2 | `(2,1) -> T` cap `6` |
| `(2, 2)` | `#` | 1 | 2 | 0 | 0 | `S -> (2,2)` cap `2` |
| `(2, 3)` | `.` | 2 | 2 | 8 | 2 | `(2,3) -> T` cap `6` |

After canceling shared costs, `baseCost` equals `16 + 1 + 2 + 2 = 21`. Putting `(1, 1)` and `(1, 3)` on the grass side leaves the other four cells on the hole side. That cut breaks `S -> (2, 2)` (cost `2`) and four interior edges (cost `4`), giving `21 + 6 = 27`.

```mermaid
flowchart LR
  S["Source S (Grass)"] --> C22["(2,2) cap 2"]
  S --> C11["(1,1) cap 3"]
  S --> C13["(1,3) cap 3"]
  C11 ---|"b=1"| C12["(1,2)"]
  C11 ---|"b=1"| C21["(2,1)"]
  C13 ---|"b=1"| C12
  C13 ---|"b=1"| C23["(2,3)"]
  C12 --> T["Sink T (Hole)"]
  C21 --> T
  C23 --> T
```

This cut gives a minimum flow of `6`, beating all-grass (`40`), unchanged interior (`28`), and all-holes (`29`).

## Code

Input is read once into a buffer, and integers and grid patches are scanned by index with no token splitting.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  let inputLength = inputData.len
  while scanPos < inputLength and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  return value

proc nextPatch(inputData: string, scanPos: var int): char =
  let inputLength = inputData.len
  while scanPos < inputLength and inputData[scanPos] != '.' and inputData[scanPos] != '#':
    inc scanPos
  if scanPos < inputLength:
    let patchChar = inputData[scanPos]
    inc scanPos
    return patchChar
  return '#'
```

Skipping non-digit and non-patch characters handles blank lines, extra spaces, tabs, and CRLF line endings. Each character is visited once, so scanning costs `O(input bytes)`.

The graph stores forward and reverse edges in paired slots (`edgeIndex` and `edgeIndex xor 1`) inside preallocated flat arrays.

```nim
proc resetGraph(nodeCount: int) =
  for nodeIndex in 0 ..< nodeCount:
    headEdge[nodeIndex] = -1
  edgeCount = 0

proc addEdge(fromNode, toNode, forwardCap, reverseCap: int) =
  edgeTo[edgeCount] = toNode
  edgeCap[edgeCount] = forwardCap
  edgeNext[edgeCount] = headEdge[fromNode]
  headEdge[fromNode] = edgeCount
  inc edgeCount
  edgeTo[edgeCount] = fromNode
  edgeCap[edgeCount] = reverseCap
  edgeNext[edgeCount] = headEdge[toNode]
  headEdge[toNode] = edgeCount
  inc edgeCount
```

Resetting only touches `nodeCount` entries, avoiding per-case heap allocation. Adding an edge pair takes `O(1)` time.

Dinic's algorithm alternates shortest-path layering (`buildLevelGraph`) and blocking-flow pushes (`pushBlockingFlow`).

```nim
proc buildLevelGraph(nodeCount, sourceNode, sinkNode: int): bool =
  for nodeIndex in 0 ..< nodeCount:
    nodeLevel[nodeIndex] = -1
  var queueHead = 0
  var queueTail = 0
  nodeLevel[sourceNode] = 0
  bfsQueue[queueTail] = sourceNode
  inc queueTail
  while queueHead < queueTail:
    let activeNode = bfsQueue[queueHead]
    inc queueHead
    let nextLevel = nodeLevel[activeNode] + 1
    var edgeIndex = headEdge[activeNode]
    while edgeIndex != -1:
      if edgeCap[edgeIndex] > 0:
        let neighborNode = edgeTo[edgeIndex]
        if nodeLevel[neighborNode] == -1:
          nodeLevel[neighborNode] = nextLevel
          if neighborNode == sinkNode:
            return true
          bfsQueue[queueTail] = neighborNode
          inc queueTail
      edgeIndex = edgeNext[edgeIndex]
  return false

proc pushBlockingFlow(activeNode, sinkNode, incomingLimit: int): int =
  if activeNode == sinkNode:
    return incomingLimit
  var pushedTotal = 0
  var remainingLimit = incomingLimit
  var edgeIndex = currentEdge[activeNode]
  while edgeIndex != -1 and remainingLimit > 0:
    currentEdge[activeNode] = edgeIndex
    let residualCap = edgeCap[edgeIndex]
    let neighborNode = edgeTo[edgeIndex]
    if residualCap > 0 and nodeLevel[neighborNode] == nodeLevel[activeNode] + 1:
      let stepLimit = min(remainingLimit, residualCap)
      let sentFlow = pushBlockingFlow(neighborNode, sinkNode, stepLimit)
      if sentFlow > 0:
        edgeCap[edgeIndex] -= sentFlow
        edgeCap[edgeIndex xor 1] += sentFlow
        pushedTotal += sentFlow
        remainingLimit -= sentFlow
    edgeIndex = edgeNext[edgeIndex]
  if pushedTotal == 0:
    nodeLevel[activeNode] = -1
  else:
    currentEdge[activeNode] = edgeIndex
  return pushedTotal

proc maxFlowDinic(nodeCount, sourceNode, sinkNode: int): int =
  var totalFlow = 0
  while buildLevelGraph(nodeCount, sourceNode, sinkNode):
    for nodeIndex in 0 ..< nodeCount:
      currentEdge[nodeIndex] = headEdge[nodeIndex]
    while true:
      let augmented = pushBlockingFlow(sourceNode, sinkNode, infiniteFlow)
      if augmented == 0:
        break
      totalFlow += augmented
  return totalFlow
```

Returning as soon as `sinkNode` is labeled stops the BFS early while keeping all valid shortest layers intact. Dead-end nodes set `nodeLevel[activeNode] = -1`, and `currentEdge` skips saturated edges within the same phase.

`solveCase` tallies forced border fills, builds the interior cut network, cancels shared terminal penalties, and adds the max flow.

```nim
proc solveCase(gridWidth, gridHeight, digCost, fillCost, boundaryCost: int): int =
  var baseCost = 0
  for rowIndex in 0 ..< gridHeight:
    let rowOffset = rowIndex * gridWidth
    let onRowBorder = (rowIndex == 0 or rowIndex == gridHeight - 1)
    for colIndex in 0 ..< gridWidth:
      let onColBorder = (colIndex == 0 or colIndex == gridWidth - 1)
      if (onRowBorder or onColBorder) and gridCells[rowOffset + colIndex] == '.':
        baseCost += fillCost

  let interiorWidth = gridWidth - 2
  let interiorHeight = gridHeight - 2
  if interiorWidth <= 0 or interiorHeight <= 0:
    return baseCost

  let interiorCount = interiorWidth * interiorHeight
  let sourceNode = interiorCount
  let sinkNode = interiorCount + 1
  let nodeCount = interiorCount + 2
  resetGraph(nodeCount)

  for rowIndex in 1 ..< gridHeight - 1:
    let gridRowOffset = rowIndex * gridWidth
    let nodeRowOffset = (rowIndex - 1) * interiorWidth
    for colIndex in 1 ..< gridWidth - 1:
      let cellNode = nodeRowOffset + (colIndex - 1)
      var holePenalty = 0
      var grassPenalty = 0
      if gridCells[gridRowOffset + colIndex] == '#':
        holePenalty = digCost
      else:
        grassPenalty = fillCost

      if rowIndex == 1:
        holePenalty += boundaryCost
      if rowIndex == gridHeight - 2:
        holePenalty += boundaryCost
      if colIndex == 1:
        holePenalty += boundaryCost
      if colIndex == gridWidth - 2:
        holePenalty += boundaryCost

      let sharedCost = min(holePenalty, grassPenalty)
      baseCost += sharedCost
      holePenalty -= sharedCost
      grassPenalty -= sharedCost

      if holePenalty > 0:
        addEdge(sourceNode, cellNode, holePenalty, 0)
      if grassPenalty > 0:
        addEdge(cellNode, sinkNode, grassPenalty, 0)

      if colIndex + 1 < gridWidth - 1:
        addEdge(cellNode, cellNode + 1, boundaryCost, boundaryCost)
      if rowIndex + 1 < gridHeight - 1:
        addEdge(cellNode, cellNode + interiorWidth, boundaryCost, boundaryCost)

  return baseCost + maxFlowDinic(nodeCount, sourceNode, sinkNode)
```

Checking all four border conditions independently ensures a single cell in a `3 x 3` grid counts all four walls. Emitting right and down interior edges adds each pair once with symmetric capacity `boundaryCost`.

The driver reads stdin into `inputData`, solves each case, and writes answers through a block-buffered output string.

```nim
proc runProgram() =
  var inputData = ""
  var inputLine = ""
  while stdin.readLine(inputLine):
    inputData.add(inputLine)
    inputData.add('\n')

  var scanPos = 0
  let testCaseCount = nextInt(inputData, scanPos)
  var outputBuffer = ""

  for caseIndex in 0 ..< testCaseCount:
    let gridWidth = nextInt(inputData, scanPos)
    let gridHeight = nextInt(inputData, scanPos)
    let digCost = nextInt(inputData, scanPos)
    let fillCost = nextInt(inputData, scanPos)
    let boundaryCost = nextInt(inputData, scanPos)
    for rowIndex in 0 ..< gridHeight:
      let rowOffset = rowIndex * gridWidth
      for colIndex in 0 ..< gridWidth:
        gridCells[rowOffset + colIndex] = nextPatch(inputData, scanPos)

    let minCost = solveCase(gridWidth, gridHeight, digCost, fillCost, boundaryCost)
    outputBuffer.add($minCost)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

Flushing every 256 KiB avoids per-line output overhead while capping buffer memory. A final flush writes the remaining answers.

## Complexity

Let `V = (w - 2)(h - 2) + 2` be the node count and `E` the directed edge count (`E <= 6V`). This table lists time and space per phase.

| Phase | Time | Space |
|---|---|---|
| Bulk read and scan | `O(T * w * h)` | `O(input bytes)` |
| Graph construction | `O(w * h)` per case | `O(V + E)` reused |
| Dinic's max flow | `O(V^2 * E)` worst case (far faster on grid cuts) | `O(V + E)` reused |
| Buffered output | `O(T)` | `O(flushBlockBytes)` |
| Total | `O(T * V^2 * E)` bound | `O(input bytes + V + E)` |

A brute-force search tries `2^(2304)` layouts per maximum grid, whereas Dinic's algorithm finishes quickly within the time limit using static arrays.
