# GCPC11I — Suiting Weavers (SPOJ)

https://www.spoj.com/problems/GCPC11I/

## Problem

Each weaver starts with a nest of known fiber count and collects fibers only inside a circular territory. Determine if all reachable fiber piles can be distributed so no rival ends with more fibers than Willy.

The first line holds `T`, the number of test cases.
Each test case starts with `W` (weavers, Willy first) and `P` (fiber piles).
Next follow `W` lines with `x y f r` for each nest position, starting fibers, and search radius.
Then follow `P` lines with `x y f` for each pile position and fiber count.
Print `Suiting Success` if ties or wins are possible for Willy, else print `Lonesome Willy`.

This table lists the input bounds and judge limits for one submission.

| Quantity | Limit |
| :--- | :--- |
| Test cases `T` | `1 <= T <= 100` |
| Weavers `W` | `1 <= W <= 100` |
| Fiber piles `P` | `1 <= P <= 400` |
| Coordinates `x, y` and radius `r` | `0 <= x, y, r <= 10000` |
| Fiber counts `f` | `1 <= f <= 10000` |
| Time limit | `2493 ms` |
| Source limit | `50000 B` |
| Memory limit | `1536 MB` |

Every distance fits inside 64-bit integer arithmetic without floating point error.

Sample input and output follow verbatim from the statement.

```text
2
3 2
0 0 1 10
10 0 1 10
20 0 1 10
5 0 2
15 0 4
3 2
0 0 1 10
10 0 1 10
20 0 1 10
5 0 2
15 0 5
```

```text
Suiting Success
Lonesome Willy
```

## Idea

Think of pouring buckets of fibers into rival barrels that each hold only up to Willy's final height. Willy first collects every pile inside his own circle to raise that ceiling as high as possible. Then Dinic's max-flow algorithm checks whether the remaining reachable piles fit inside the rivals' spare capacities.

Each weaver-pile check uses exact squared Euclidean distance, costing constant time per pair.
Piles reachable by zero rivals drop out, and single-rival piles subtract directly from that rival's spare room.
A naive search tries all assignments of fibers across piles and explodes exponentially with `P`.

This max-flow reduction turns a huge combinatorial assignment into one small bipartite network per test case.

## Why It Works

1. Willy takes every pile within his radius `r`.
   Moving any fiber from a rival back to Willy raises Willy's total by one and lowers that rival by one.
   So taking all reachable piles never hurts feasibility.
2. Each rival `i` gets spare capacity `willyTotal - f_i`.
   If any rival starts above `willyTotal`, that case immediately outputs `Lonesome Willy`.
3. A pile reachable by zero rivals stays on the ground and never enters any nest.
4. A pile reachable by one rival has only one legal destination.
   Subtracting its fibers straight from that rival's capacity preserves feasibility exactly.
5. Remaining piles and rivals form a bipartite flow network (two disjoint node groups with edges between them).
   The answer is `Suiting Success` if and only if maximum flow equals the total fibers in those remaining piles.
6. Comparing squared distances avoids `sqrt` rounding bugs on exact circle boundaries.

Each term in the reduction plays a single exact role.

| Term | Formula | Role |
| :--- | :--- | :--- |
| Reachability test | `(px - wx)^2 + (py - wy)^2 <= r^2` | Exact closed-disk membership check |
| Willy ceiling | `willyTotal = wf_0 + sum(pf_j reachable by 0)` | Maximum final nest size for Willy |
| Rival spare room | `rivalCapacity[i] = willyTotal - wf_i` | Extra fibers rival `i` can absorb |
| Source edge | `source -> pile_j` with cap `pf_j` | Forces all fibers of pile `j` to leave |
| Bridge edge | `pile_j -> rival_i` with cap `pf_j` | Allows only reachable rivals to take pile `j` |
| Sink edge | `rival_i -> sink` with cap `rivalCapacity[i]` | Caps rival `i` at `willyTotal` |

The flow network enforces every reachability rule and every nest cap at the same time.

Here is a worked trace of the two sample cases.

| Step | Case 1 (`pile 1 = 4`) | Case 2 (`pile 1 = 5`) |
| :--- | :--- | :--- |
| Willy reaches pile 0 `(5,0)` | `5^2 + 0^2 = 25 <= 100` | `5^2 + 0^2 = 25 <= 100` |
| `willyTotal` | `1 + 2 = 3` | `1 + 2 = 3` |
| Rival 1 cap at `(10,0)` | `3 - 1 = 2` | `3 - 1 = 2` |
| Rival 2 cap at `(20,0)` | `3 - 1 = 2` | `3 - 1 = 2` |
| Pile 1 `(15,0)` owners | Rival 1 (`25 <= 100`), Rival 2 (`25 <= 100`) | Rival 1 (`25 <= 100`), Rival 2 (`25 <= 100`) |
| Flow sent | `2` to Rival 1, `2` to Rival 2 (`4 == 4`) | `2` to Rival 1, `2` to Rival 2 (`4 < 5`) |
| Output | `Suiting Success` | `Lonesome Willy` |

Changing pile 1 from `4` to `5` exceeds total rival capacity by one fiber and flips the verdict.

```mermaid
flowchart LR
  S["source"] -->|"cap pf"| P["pileNode"]
  P -->|"cap pf (in disk)"| R["rivalNode"]
  R -->|"cap willyTotal - wf"| T["sink"]
```

## Code

The whole program lives in `solution.nim` and reuses flat global arrays across all test cases.

### Input Scanner

This routine reads non-negative integers directly from one preloaded input string without splitting tokens.

```nim
proc nextInt(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let code = int(inputData[scanPos])
    if code >= firstDigitValue and code <= lastDigitValue:
      break
    inc scanPos
  var value: int64 = 0
  while scanPos < totalLen:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + int64(digit)
    inc scanPos
  result = value
```

Loop bound: `scanPos` advances strictly through `inputData.len` once across the whole run.
Trap avoided: skipping non-digit bytes handles blank lines, tabs, and `CRLF` endings cleanly.
Cost: `O(1)` per input character with zero heap allocation per token.

### Level Graph BFS

This pass assigns shortest hop distances from `sourceNode` using only edges with positive residual capacity.

```nim
proc buildLevelGraph(nodeCount: int, sourceNode: int, sinkNode: int): bool =
  for nodeIndex in 0 ..< nodeCount:
    nodeLevel[nodeIndex] = -1
  nodeLevel[sourceNode] = 0
  var queueHead = 0
  var queueTail = 0
  bfsQueue[queueTail] = sourceNode
  inc queueTail
  while queueHead < queueTail:
    let currNode = bfsQueue[queueHead]
    inc queueHead
    var edgeIndex = edgeHead[currNode]
    while edgeIndex != -1:
      let nextNode = edgeTo[edgeIndex]
      if edgeCap[edgeIndex] > 0 and nodeLevel[nextNode] == -1:
        nodeLevel[nextNode] = nodeLevel[currNode] + 1
        if nextNode == sinkNode:
          return true
        bfsQueue[queueTail] = nextNode
        inc queueTail
      edgeIndex = edgeNext[edgeIndex]
  result = nodeLevel[sinkNode] != -1
```

Loop bound: visits at most `nodeCount` nodes and scans at most `edgeCount` directed edges per phase.
Trap avoided: returning as soon as `sinkNode` gets a level avoids expanding farther vertices.
Cost: `O(V + E)` per Dinic phase.

### Iterative Blocking Flow

This loop pushes augmenting paths along the level graph using an explicit stack instead of recursion.

```nim
proc pushBlockingFlow(nodeCount: int, sourceNode: int, sinkNode: int): int64 =
  for nodeIndex in 0 ..< nodeCount:
    currentEdge[nodeIndex] = edgeHead[nodeIndex]
  var pushedTotal: int64 = 0
  var stackTop = 0
  stackNode[0] = sourceNode
  while stackTop >= 0:
    let currNode = stackNode[stackTop]
    if currNode == sinkNode:
      var bottleneck = infiniteFlow
      for stepIndex in 0 ..< stackTop:
        let usedEdge = stackEdge[stepIndex]
        if edgeCap[usedEdge] < bottleneck:
          bottleneck = edgeCap[usedEdge]
      var rewindTop = stackTop
      for stepIndex in 0 ..< stackTop:
        let usedEdge = stackEdge[stepIndex]
        edgeCap[usedEdge] = edgeCap[usedEdge] - bottleneck
        edgeCap[usedEdge xor 1] = edgeCap[usedEdge xor 1] + bottleneck
        if edgeCap[usedEdge] == 0 and rewindTop > stepIndex:
          rewindTop = stepIndex
      pushedTotal = pushedTotal + bottleneck
      stackTop = rewindTop
      continue
    var edgeIndex = currentEdge[currNode]
    var foundNext = false
    while edgeIndex != -1:
      let nextNode = edgeTo[edgeIndex]
      if edgeCap[edgeIndex] > 0 and nodeLevel[nextNode] == nodeLevel[currNode] + 1:
        currentEdge[currNode] = edgeIndex
        stackEdge[stackTop] = edgeIndex
        inc stackTop
        stackNode[stackTop] = nextNode
        foundNext = true
        break
      edgeIndex = edgeNext[edgeIndex]
    if not foundNext:
      currentEdge[currNode] = -1
      nodeLevel[currNode] = -1
      dec stackTop
  result = pushedTotal
```

Loop bound: each dead-end pop discards a node and each rewind saturates at least one edge.
Trap avoided: `usedEdge xor 1` updates the paired reverse edge with zero extra pointer storage.
Cost: `O(V * E)` worst case per phase with zero recursion stack risk.

### Case Solver

This routine computes Willy's ceiling, resolves zero-rival and single-rival piles directly, and runs Dinic on the rest.

```nim
proc solveCase(weaverCount: int, pileCount: int): bool =
  let willyX = weaverX[0]
  let willyY = weaverY[0]
  let willyRadiusSq = weaverRadiusSq[0]
  var willyTotal = weaverFibers[0]
  for pileIndex in 0 ..< pileCount:
    let dx = pileX[pileIndex] - willyX
    let dy = pileY[pileIndex] - willyY
    if dx * dx + dy * dy <= willyRadiusSq:
      willyTotal = willyTotal + pileFibers[pileIndex]
      pileHandled[pileIndex] = true
    else:
      pileHandled[pileIndex] = false
  if weaverCount <= 1:
    return true
  for rivalIndex in 1 ..< weaverCount:
    let allowedExtra = willyTotal - weaverFibers[rivalIndex]
    if allowedExtra < 0:
      return false
    rivalCapacity[rivalIndex] = allowedExtra
  for pileIndex in 0 ..< pileCount:
    if pileHandled[pileIndex]:
      continue
    var reachCount = 0
    var firstRival = -1
    let rowOffset = pileIndex * maxWeavers
    let currentPileX = pileX[pileIndex]
    let currentPileY = pileY[pileIndex]
    for rivalIndex in 1 ..< weaverCount:
      let dx = currentPileX - weaverX[rivalIndex]
      let dy = currentPileY - weaverY[rivalIndex]
      if dx * dx + dy * dy <= weaverRadiusSq[rivalIndex]:
        pileReachMatrix[rowOffset + rivalIndex] = true
        if reachCount == 0:
          firstRival = rivalIndex
        inc reachCount
      else:
        pileReachMatrix[rowOffset + rivalIndex] = false
    if reachCount == 0:
      pileHandled[pileIndex] = true
    elif reachCount == 1:
      rivalCapacity[firstRival] = rivalCapacity[firstRival] - pileFibers[pileIndex]
      if rivalCapacity[firstRival] < 0:
        return false
      pileHandled[pileIndex] = true
  var remainingNeeded: int64 = 0
  var activeRivalCount = 0
  var totalRivalSlack: int64 = 0
  let sourceNode = 0
  let sinkNode = 1
  var nodeCount = 2
  for rivalIndex in 1 ..< weaverCount:
    if rivalCapacity[rivalIndex] > 0:
      rivalNodeId[rivalIndex] = nodeCount
      inc nodeCount
      inc activeRivalCount
      totalRivalSlack = totalRivalSlack + rivalCapacity[rivalIndex]
    else:
      rivalNodeId[rivalIndex] = -1
  var activePileCount = 0
  for pileIndex in 0 ..< pileCount:
    if pileHandled[pileIndex]:
      continue
    pileNodeId[pileIndex] = nodeCount
    inc nodeCount
    inc activePileCount
    remainingNeeded = remainingNeeded + pileFibers[pileIndex]
  if remainingNeeded == 0:
    return true
  if activeRivalCount == 0 or totalRivalSlack < remainingNeeded:
    return false
  resetGraph(nodeCount)
  for rivalIndex in 1 ..< weaverCount:
    if rivalNodeId[rivalIndex] != -1:
      addEdge(rivalNodeId[rivalIndex], sinkNode, rivalCapacity[rivalIndex])
  for pileIndex in 0 ..< pileCount:
    if pileHandled[pileIndex]:
      continue
    let currentPileNode = pileNodeId[pileIndex]
    let rowOffset = pileIndex * maxWeavers
    var positiveNeighborCount = 0
    for rivalIndex in 1 ..< weaverCount:
      if pileReachMatrix[rowOffset + rivalIndex] and rivalNodeId[rivalIndex] != -1:
        addEdge(currentPileNode, rivalNodeId[rivalIndex], pileFibers[pileIndex])
        inc positiveNeighborCount
    if positiveNeighborCount == 0:
      return false
    addEdge(sourceNode, currentPileNode, pileFibers[pileIndex])
  if activePileCount == 0:
    return true
  let matchedFlow = computeMaxFlow(nodeCount, sourceNode, sinkNode)
  result = matchedFlow == remainingNeeded
```

Loop bound: scans at most `W * P <= 40000` pairs before building a graph with at most `501` nodes.
Trap avoided: checking `positiveNeighborCount == 0` catches piles whose only rivals dropped to zero capacity.
Cost: `O(W * P)` setup plus one Dinic max-flow run.

### Buffered Main Driver

This driver reads all input into one string, writes answers into a block buffer, and flushes once at exit.

```nim
proc main() =
  var inputData = ""
  var line = ""
  while readLine(stdin, line):
    inputData.add(line)
    inputData.add('\n')
  var scanPos = 0
  let testCaseCount = int(nextInt(inputData, scanPos))
  var outputBuffer = ""
  for caseIndex in 0 ..< testCaseCount:
    let weaverCount = int(nextInt(inputData, scanPos))
    let pileCount = int(nextInt(inputData, scanPos))
    for weaverIndex in 0 ..< weaverCount:
      weaverX[weaverIndex] = nextInt(inputData, scanPos)
      weaverY[weaverIndex] = nextInt(inputData, scanPos)
      weaverFibers[weaverIndex] = nextInt(inputData, scanPos)
      let radius = nextInt(inputData, scanPos)
      weaverRadiusSq[weaverIndex] = radius * radius
    for pileIndex in 0 ..< pileCount:
      pileX[pileIndex] = nextInt(inputData, scanPos)
      pileY[pileIndex] = nextInt(inputData, scanPos)
      pileFibers[pileIndex] = nextInt(inputData, scanPos)
    if solveCase(weaverCount, pileCount):
      outputBuffer.add(successLine)
    else:
      outputBuffer.add(failureLine)
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

Loop bound: reads each line once and executes `testCaseCount <= 100` iterations.
Trap avoided: appending `'\n'` after `readLine` keeps adjacent tokens separate even without a trailing newline.
Cost: linear in total input and output bytes.

## Complexity

Let `V <= W + P + 1` and `E <= W * P + W + P` for each test case.

This table breaks down time and memory per phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O(input bytes)` | `O(input bytes)` |
| Reachability matrix | `O(W * P)` | `O(W * P)` |
| Graph construction | `O(W * P)` | `O(V + E)` |
| Dinic max flow | `O(V^2 * E)` worst case | `O(V + E)` |
| Buffered output | `O(T)` | `O(1)` capped at `256 KiB` |
| **Total per test case** | **`O(V^2 * E)`** | **`O(V + E)`** |

In contrast, enumerating every fiber assignment across piles takes exponential time in `P` and fails immediately on real inputs.
This flat, iterative Dinic design keeps both memory and runtime tiny across all legal test cases.
