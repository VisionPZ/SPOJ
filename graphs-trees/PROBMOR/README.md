# PROBMOR — Problems in Moria (SPOJ)

<https://www.spoj.com/problems/PROBMOR/>

## Problem

Each test case gives an undirected graph of tunnel junctions and capacities, plus one starting junction. Find every non-source articulation point (a junction whose removal splits the connected graph), or use all non-source junctions if none exist.

For each chosen junction, compute the maximum flow (maximum number of workers) from the start junction to that junction. Print those totals in decreasing order.

Input repeats until EOF (end of file). Each case starts with point count `X` and tunnel count `Y`, followed by `Y` lines of `A`, `B`, `C`. One final line holds the start point `S`.

Output prints `Case k`, a blank line, `Points: Z`, and `Z` lines with flows in decreasing order. One blank line separates consecutive cases.

The table lists the problem bounds and judge limits.

| item | bound |
|---|---|
| points `X` | `1 <= X <= 100` |
| tunnels `Y` | `Y >= 1` |
| endpoints `A`, `B` | `1 <= A, B <= 100` |
| capacity `C` | positive integer |
| judge limits | 1 s, 1536 MB, 50000 B source |

Every tunnel count fits in a 64-bit integer for capacities up to `10^15`.

Sample input:

```
4 5
1 2 5
1 4 8
2 3 3
2 4 11
3 4 6
1
5 6
1 2 5
1 4 8
2 3 3
2 4 11
3 4 6
4 5 12
2
```

Sample output:

```
Case 1

Points: 3
13
13
9

Case 2

Points: 1
19
```

## Idea

Think of the tunnels as water pipes and cut vertices (articulation points) as pinch points on a road map. First collapse duplicate tunnels into one combined pipe per pair of junctions, ignoring self-loops.

Run an iterative Tarjan search from `sourcePoint` to mark every non-source pinch point. If none appear, keep every other junction as a candidate.

Run Dinic max flow once per candidate from `sourcePoint` to that candidate, then sort results descending. Testing every vertex removal separately repeats graph scans, and pushing one path at a time stalls on large capacities.

Collapse duplicates, pick pinch points, and run Dinic to keep each case fast.

## Why It Works

1. Parallel undirected tunnels between the same two junctions share every cut, so their capacities sum without changing any max flow.
2. Self-loops never cross a cut and never change connectivity, so dropping them keeps both answers exact.
3. In Tarjan's depth-first search (DFS), a non-root node `parentNode` is a cut vertex when a child `currentNode` has `lowLink[currentNode] >= discTime[parentNode]`.
4. Each undirected edge starts with capacity `C` both ways. Sending `f` forward leaves `C - f` forward and `C + f` backward.
5. Dinic builds shortest-path level graphs with breadth-first search (BFS) and drains blocking flows with current-arc DFS, skipping dead ends immediately.
6. The fallback lists every vertex except `sourcePoint` whenever no non-source cut vertex exists, including when `sourcePoint` is the sole cut vertex.

The table explains each core term in the program.

| term | meaning |
|---|---|
| `baseCapacity[u][v]` | summed undirected capacity between junctions `u` and `v` |
| `discTime[node]` | discovery order during the Tarjan DFS |
| `lowLink[node]` | earliest discovery time reachable from the subtree |
| `isCutVertex[node]` | marks a non-source junction separating parts of the component |
| `edgeCap[edgeIdx]` | remaining residual capacity on directed edge `edgeIdx` |
| `level[node]` | shortest edge count from `sourcePoint` in the residual graph |

Together, these six arrays keep both connectivity and flow state exact across cases.

Worked example on Sample Case 2 (`X = 5`, `sourcePoint = 2`):

| step | state | result |
|---|---|---|
| collapse tunnels | `1-2:5`, `1-4:8`, `2-3:3`, `2-4:11`, `3-4:6`, `4-5:12` | 6 undirected edges |
| Tarjan from `2` | removing `4` separates `5` from `{1, 2, 3}` | candidate list `[4]` |
| Dinic `2 -> 4` | paths `2-4` (11), `2-1-4` (5), `2-3-4` (3) | total flow `19` |

Case 2 prints `Points: 1` followed by `19`. Sample Case 1 has no cut vertex, so candidates `[2, 3, 4]` yield flows `13`, `13`, and `9`.

## Code

Bulk input reader and integer scanner parse the whole stream from one string buffer.

```nim
proc readAllStdin(): string =
  var chunk = newString(readChunkBytes)
  result = newStringOfCap(flushBlockBytes)
  while true:
    let gotBytes = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if gotBytes <= 0:
      break
    let oldLen = result.len
    result.setLen(oldLen + gotBytes)
    copyMem(addr result[oldLen], addr chunk[0], gotBytes)

proc nextInt(inputData: string, scanPos: var int, parsedValue: var int64): bool =
  let totalLen = inputData.len
  while scanPos < totalLen and int(inputData[scanPos]) <= 32:
    inc scanPos
  if scanPos >= totalLen:
    return false
  var value: int64 = 0
  while scanPos < totalLen:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + int64(digit)
    inc scanPos
  parsedValue = value
  return true
```

`scanPos` advances through `inputData` in `O(bytes)` time with zero per-token allocations. Skipping ASCII bytes `<= 32` handles blank lines, tabs, and CRLF line endings cleanly.

Iterative Tarjan search marks non-source cut vertices in `sourcePoint`'s connected component.

```nim
proc findCutVertices(sourcePoint, pointCount: int) =
  for node in 1..pointCount:
    visited[node] = false
    isCutVertex[node] = false
  var timer = 0
  var stackTop = 0
  visited[sourcePoint] = true
  inc timer
  discTime[sourcePoint] = timer
  lowLink[sourcePoint] = timer
  dfsNodeStack[stackTop] = sourcePoint
  dfsParentStack[stackTop] = 0
  dfsEdgeStack[stackTop] = 0
  inc stackTop
  while stackTop > 0:
    let frameIdx = stackTop - 1
    let currentNode = dfsNodeStack[frameIdx]
    let parentNode = dfsParentStack[frameIdx]
    let neighborIdx = dfsEdgeStack[frameIdx]
    if neighborIdx < adjCount[currentNode]:
      dfsEdgeStack[frameIdx] = neighborIdx + 1
      let nextNode = adjNodes[currentNode][neighborIdx]
      if nextNode == parentNode:
        continue
      if not visited[nextNode]:
        visited[nextNode] = true
        inc timer
        discTime[nextNode] = timer
        lowLink[nextNode] = timer
        dfsNodeStack[stackTop] = nextNode
        dfsParentStack[stackTop] = currentNode
        dfsEdgeStack[stackTop] = 0
        inc stackTop
      elif discTime[nextNode] < lowLink[currentNode]:
        lowLink[currentNode] = discTime[nextNode]
    else:
      dec stackTop
      if parentNode != 0:
        if lowLink[currentNode] < lowLink[parentNode]:
          lowLink[parentNode] = lowLink[currentNode]
        if parentNode != sourcePoint and lowLink[currentNode] >= discTime[parentNode]:
          isCutVertex[parentNode] = true
```

The explicit stack visits each vertex and undirected edge once in `O(V + E)` time. Guarding `parentNode != sourcePoint` stops the start junction from entering the cut-vertex list.

Undirected edge insertion sets both residual directions to the full combined capacity.

```nim
proc addUndirectedEdge(firstNode, secondNode: int, capacity: int64) =
  let forwardIdx = edgeCount
  let backwardIdx = edgeCount + 1
  edgeTo[forwardIdx] = secondNode
  edgeRev[forwardIdx] = backwardIdx
  edgeOrigCap[forwardIdx] = capacity
  edgeNext[forwardIdx] = edgeHead[firstNode]
  edgeHead[firstNode] = forwardIdx
  edgeTo[backwardIdx] = firstNode
  edgeRev[backwardIdx] = forwardIdx
  edgeOrigCap[backwardIdx] = capacity
  edgeNext[backwardIdx] = edgeHead[secondNode]
  edgeHead[secondNode] = backwardIdx
  edgeCount = edgeCount + 2
```

Each pair uses indices `forwardIdx` and `backwardIdx` in flat arrays, costing `O(1)` time. Storing `edgeOrigCap` lets each sink reset residual capacities without rebuilding adjacency links.

Dinic builds a BFS level graph and pushes blocking flow with current-arc pointers.

```nim
proc buildLevelGraph(sourcePoint, sinkPoint, pointCount: int): bool =
  for node in 1..pointCount:
    level[node] = -1
  var headIdx = 0
  var tailIdx = 0
  level[sourcePoint] = 0
  bfsQueue[tailIdx] = sourcePoint
  inc tailIdx
  while headIdx < tailIdx:
    let currentNode = bfsQueue[headIdx]
    inc headIdx
    var edgeIdx = edgeHead[currentNode]
    while edgeIdx != -1:
      let nextNode = edgeTo[edgeIdx]
      if edgeCap[edgeIdx] > 0 and level[nextNode] == -1:
        level[nextNode] = level[currentNode] + 1
        if nextNode == sinkPoint:
          return true
        bfsQueue[tailIdx] = nextNode
        inc tailIdx
      edgeIdx = edgeNext[edgeIdx]
  return false

proc pushFlow(currentNode, sinkPoint: int, flowLimit: int64): int64 =
  if currentNode == sinkPoint or flowLimit == 0:
    return flowLimit
  var totalSent: int64 = 0
  var remaining = flowLimit
  var edgeIdx = workEdge[currentNode]
  while edgeIdx != -1:
    workEdge[currentNode] = edgeIdx
    let nextNode = edgeTo[edgeIdx]
    if edgeCap[edgeIdx] > 0 and level[nextNode] == level[currentNode] + 1:
      var stepBound = remaining
      if edgeCap[edgeIdx] < stepBound:
        stepBound = edgeCap[edgeIdx]
      let pushed = pushFlow(nextNode, sinkPoint, stepBound)
      if pushed > 0:
        edgeCap[edgeIdx] = edgeCap[edgeIdx] - pushed
        let revIdx = edgeRev[edgeIdx]
        edgeCap[revIdx] = edgeCap[revIdx] + pushed
        totalSent = totalSent + pushed
        remaining = remaining - pushed
        if remaining == 0:
          return totalSent
    edgeIdx = edgeNext[edgeIdx]
  workEdge[currentNode] = -1
  if totalSent == 0:
    level[currentNode] = -1
  return totalSent
```

Returning early when `nextNode == sinkPoint` avoids scanning deeper layers in BFS. Updating `workEdge[currentNode]` skips saturated edges, and clearing `level[currentNode]` prunes dead ends.

`computeMaxFlow` restores capacities and loops Dinic phases; `sortDescending` orders the answers.

```nim
proc computeMaxFlow(sourcePoint, sinkPoint, pointCount: int): int64 =
  if not visited[sinkPoint]:
    return 0
  for edgeIdx in 0..<edgeCount:
    edgeCap[edgeIdx] = edgeOrigCap[edgeIdx]
  var totalFlow: int64 = 0
  while buildLevelGraph(sourcePoint, sinkPoint, pointCount):
    for node in 1..pointCount:
      workEdge[node] = edgeHead[node]
    while true:
      let pushed = pushFlow(sourcePoint, sinkPoint, maxFlowLimit)
      if pushed == 0:
        break
      totalFlow = totalFlow + pushed
  return totalFlow
```

Unreachable sinks return `0` immediately using `visited[sinkPoint]` from Tarjan's pass.

```nim
proc sortDescending(itemCount: int) =
  for i in 1..<itemCount:
    let keyValue = flowResults[i]
    var shiftIdx = i - 1
    while shiftIdx >= 0 and flowResults[shiftIdx] < keyValue:
      flowResults[shiftIdx + 1] = flowResults[shiftIdx]
      dec shiftIdx
    flowResults[shiftIdx + 1] = keyValue
```

Insertion sort runs over at most `X - 1 <= 99` entries in `O(Z^2)` time.

`solve` collapses edges, chooses candidates, evaluates flows, and writes buffered output blocks.

```nim
    for edgeIdx in 0..<tunnelCount:
      var rawFirst: int64 = 0
      var rawSecond: int64 = 0
      var tunnelCapacity: int64 = 0
      if not nextInt(inputData, scanPos, rawFirst):
        break
      if not nextInt(inputData, scanPos, rawSecond):
        break
      if not nextInt(inputData, scanPos, tunnelCapacity):
        break
      let firstNode = int(rawFirst)
      let secondNode = int(rawSecond)
      if firstNode == secondNode:
        continue
      baseCapacity[firstNode][secondNode] = baseCapacity[firstNode][secondNode] + tunnelCapacity
      baseCapacity[secondNode][firstNode] = baseCapacity[secondNode][firstNode] + tunnelCapacity
```

Reading directly into `baseCapacity` caps the flow graph at `E <= X(X - 1)/2 <= 4950` undirected edges. Output appends into `outputBuffer` and flushes every `262144` bytes with one final flush at EOF.

## Complexity

Here `V = X`, `E <= V(V - 1) / 2` counts unique undirected edges, and `Z <= V - 1` counts candidates.

The table lists time and space per phase for one test case.

| phase | time | space |
|---|---|---|
| parse and collapse edges | `O(Y + V^2)` | `O(V^2)` |
| iterative Tarjan DFS | `O(V + E)` | `O(V)` |
| Dinic max flow (`Z` sinks) | `O(Z * V^2 * E)` | `O(V + E)` |
| sort and format output | `O(Z^2)` | `O(1)` extra |

All arrays are statically sized for `V <= 100`.

The summary table shows the total complexity per test case.

| measure | Big O |
|---|---|
| time | `O(Y + Z * V^2 * E)` |
| space | `O(V^2)` |

Testing cut vertices by repeated removal adds `O(V * (V + E))`, and Edmonds-Karp takes `O(Z * V * E^2)` worst case.

Dinic with collapsed parallel edges and iterative Tarjan keeps every case well inside the time limit.
