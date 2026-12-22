# CIRCUITS — Circuits (SPOJ)

https://www.spoj.com/problems/CIRCUITS/

## Problem

You get an undirected simple graph of islands and routes.
Find the minimum number of new routes needed so every island sits on a simple cycle (a closed route of at least three distinct islands).

Multiple test cases follow one after another.
Each case starts with `N` (island count) and `M` (route count), followed by `M` pairs `U V` (`1 <= U < V <= N`).
Input ends with `-1 -1`, which produces no output.

Print one integer per test case on its own line: the minimum count of added routes.

The table below lists the problem constraints and judge limits.

| Item | Value |
| --- | --- |
| Islands `N` | `3 <= N <= 100` |
| Routes `M` | `1 <= M <= 1000` |
| Parallel routes | none (simple graph) |
| End marker | `-1 -1` |
| Time limit | `1000 ms` |
| Source limit | `50000 B` |

The limits fit all island and route arrays in fixed static memory.

The sample below matches the statement verbatim.

```text
3 1
1 3
9 10
1 2
2 3
1 3
7 9
5 9
5 7
6 8
4 6
4 8
8 9
4 4
1 2
1 4
1 3
2 3
12 9
1 7
2 6
4 9
9 10
8 12
1 5
1 8
8 11
4 10
-1 -1
```

Sample output:

```text
2
0
1
4
```

## Idea

Think of shrinking each tight cluster of looped roads into one hub town, leaving only single-track bridges between hubs.
Every island outside a hub sits alone as a bad node, and every hub of three or more islands is already a good node.
The graph collapses into a bridge forest where each remaining bridge separates two disconnected parts.

Find all bridges using iterative Tarjan search, contract each non-bridge group (two-edge-connected component), and build the bridge forest.
In each tree that holds at least one bad node, peel off good leaf hubs until every leaf of the pruned tree is bad.
Count leaf slots across all pruned bad trees, divide by two rounding up, and apply three tiny simple-graph exceptions.

Checking every subset of added routes would explode exponentially, while contracting bridges solves each case in linear time `O(N + M)`.
Every bad node needs one slot on a cycle, so counting pruned leaf slots gives the exact answer.

## Why It Works

1. An island belongs to a simple cycle if and only if its two-edge-connected component has size at least three.
   In a simple graph, a component of size two cannot exist because a single edge between two islands is always a bridge.
   So every component is either good (size at least three) or bad (size one).
2. Adding routes must turn every bad component into part of a cycle in the bridge forest.
   Any bridge between two good components never needs coverage unless it lies along a path connecting bad nodes.
3. For each bridge tree with at least one bad node, repeatedly drop every good leaf hub.
   A dropped good leaf sits in a pure-good branch that contains no bad node.
   After pruning, every leaf of the remaining tree is bad, and every such leaf needs at least one new route endpoint.
4. A pruned tree of size one contributes two slots.
   A new route can hit that bad node directly, adding one return endpoint in the tree.
   Otherwise a cycle enters and exits through two separate good branches.
   All leaf branch sets and single-node trees are pairwise disjoint, so half the total slots rounded up is a strict lower bound.
5. Joining all pruned bad trees end to end with `K - 1` routes forms one tree and consumes `2(K - 1)` slots.
   Pairing the remaining leaves in DFS order closes every bridge in that tree using half the remaining slots rounded up.
   The total added routes equal `ceil(totalLeafSlots / 2)`, except when the simple-graph rule forbids self-loops or parallel edges.

The table below explains each term in the final answer formula.

| Term | Meaning |
| --- | --- |
| `badTreeCount` | Bridge trees containing at least one bad node |
| `isolatedVertexCount` | Original single-node components (degree zero) |
| `isolatedEdgeCount` | Original two-node bad-only components (one edge) |
| `totalLeafSlots` | Sum of pruned leaf counts (two for a one-node pruned tree) |
| `badTreeCount == 0` | Every island already sits in a cycle, answer `0` |
| `1` tree, `1` isolated vertex or edge | Needs two distinct external routes to avoid loops or duplicates, answer `2` |
| `2` trees, `2` isolated vertices | One shared route leaves duplicates forbidden, so three routes are required, answer `3` |
| All other cases | Exact minimum is `(totalLeafSlots + 1) div 2` |

The three exceptions arise strictly because a simple graph forbids self-loops and parallel routes.

Look at the fourth sample case (`N = 12`, `M = 9`):

- Six edges are bridges: `(1, 7)`, `(2, 6)`, `(8, 12)`, `(1, 5)`, `(1, 8)`, and `(8, 11)`.
- Islands `{4, 9, 10}` form one good hub of size three and need no added routes.
- Islands `{1, 5, 7, 8, 11, 12}` form a bad tree with four leaves: `5`, `7`, `11`, and `12` (`4` slots).
- Islands `{2, 6}` form an isolated bad edge (`2` slots).
- Island `3` forms an isolated bad vertex (`2` slots).

Total values are `badTreeCount = 3`, `isolatedVertexCount = 1`, `isolatedEdgeCount = 1`, and `totalLeafSlots = 8`.
No exception triggers, so the answer is `(8 + 1) div 2 = 4`.

## Code

Input reader: reads all lines once and parses signed integers so `-1 -1` stops cleanly.

```nim
proc readNextInt(data: string, cursor: var int, parsedValue: var int): bool =
  let dataLen = data.len
  while cursor < dataLen:
    let currentChar = data[cursor]
    if currentChar == minusChar or (currentChar >= '0' and currentChar <= '9'):
      break
    cursor += 1
  if cursor >= dataLen:
    return false
  var isNegative = false
  if data[cursor] == minusChar:
    isNegative = true
    cursor += 1
  var accumulator = 0
  while cursor < dataLen:
    let digitChar = data[cursor]
    if digitChar < '0' or digitChar > '9':
      break
    accumulator = accumulator * 10 + (int(digitChar) - firstDigitValue)
    cursor += 1
  if isNegative:
    parsedValue = -accumulator
  else:
    parsedValue = accumulator
  return true
```

This loop skips spaces, tabs, and line breaks while keeping minus signs intact.
It runs in linear time over the input buffer without allocating per-token strings.

Output writer: buffers answers and flushes in 256 KiB blocks.

```nim
proc appendAnswer(answerValue: int) =
  outputBuffer.add $answerValue
  outputBuffer.add newlineChar
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Each write appends to one reusable string buffer and clears length after flushing.
This keeps output memory bounded at `flushBlockBytes`.

Bridge detection: runs iterative Tarjan search over flat adjacency arrays.

```nim
    while stackTop > 0:
      let frameIdx = stackTop - 1
      let currentIsland = stackNode[frameIdx]
      let currentEdge = stackNextEdge[frameIdx]
      if currentEdge != -1:
        stackNextEdge[frameIdx] = edgeNext[currentEdge]
        if currentEdge == stackParentEdge[frameIdx]:
          continue
        let neighbor = edgeTarget[currentEdge]
        if discoveryTime[neighbor] != -1:
          if discoveryTime[neighbor] < lowLink[currentIsland]:
            lowLink[currentIsland] = discoveryTime[neighbor]
        else:
          discoveryTime[neighbor] = visitClock
          lowLink[neighbor] = visitClock
          visitClock += 1
          stackNode[stackTop] = neighbor
          stackParentEdge[stackTop] = currentEdge xor 1
          stackNextEdge[stackTop] = headEdge[neighbor]
          stackTop += 1
      else:
        let incomingEdge = stackParentEdge[frameIdx]
        stackTop -= 1
        if incomingEdge != -1:
          let parentIsland = edgeTarget[incomingEdge]
          if lowLink[currentIsland] < lowLink[parentIsland]:
            lowLink[parentIsland] = lowLink[currentIsland]
          if lowLink[currentIsland] > discoveryTime[parentIsland]:
            edgeBridge[incomingEdge] = true
            edgeBridge[incomingEdge xor 1] = true
```

Paired half-edges sit at indices `k` and `k xor 1`, so skipping the incoming edge is one comparison.
An explicit stack avoids recursion limits and runs in `O(N + M)` time.

Component contraction: labels non-bridge groups via BFS and flags groups of size three or more.

```nim
  var componentCount = 0
  for startIsland in 0 ..< islandCount:
    if componentOf[startIsland] != -1:
      continue
    var queueHead = 0
    var queueTail = 0
    componentOf[startIsland] = componentCount
    bfsQueue[queueTail] = startIsland
    queueTail += 1
    while queueHead < queueTail:
      let currentIsland = bfsQueue[queueHead]
      queueHead += 1
      var currentEdge = headEdge[currentIsland]
      while currentEdge != -1:
        if not edgeBridge[currentEdge]:
          let neighbor = edgeTarget[currentEdge]
          if componentOf[neighbor] == -1:
            componentOf[neighbor] = componentCount
            bfsQueue[queueTail] = neighbor
            queueTail += 1
        currentEdge = edgeNext[currentEdge]
    componentSize[componentCount] = queueTail
    componentGood[componentCount] = queueTail >= 3
    componentCount += 1
```

Ignoring bridge edges partitions islands into exact two-edge-connected components.
Every component with `queueTail >= 3` already lies in a simple cycle.

Good-leaf pruning and slot counting: trims useless good leaves and applies the three exceptions.

```nim
    var pruneHead = 0
    var pruneTail = 0
    var aliveCount = treeNodeCount
    for nodePos in 0 ..< treeNodeCount:
      let currentComp = treeNodes[nodePos]
      forestAlive[currentComp] = true
      if componentGood[currentComp] and forestDegree[currentComp] <= 1:
        pruneQueue[pruneTail] = currentComp
        pruneTail += 1

    while pruneHead < pruneTail:
      let prunedComp = pruneQueue[pruneHead]
      pruneHead += 1
      if not forestAlive[prunedComp]:
        continue
      forestAlive[prunedComp] = false
      aliveCount -= 1
      var currentEdge = forestHead[prunedComp]
      while currentEdge != -1:
        let neighborComp = forestTarget[currentEdge]
        if forestAlive[neighborComp]:
          forestDegree[neighborComp] -= 1
          if componentGood[neighborComp] and forestDegree[neighborComp] <= 1:
            pruneQueue[pruneTail] = neighborComp
            pruneTail += 1
        currentEdge = forestNext[currentEdge]

    if aliveCount == 1:
      totalLeafSlots += 2
    else:
      for nodePos in 0 ..< treeNodeCount:
        let currentComp = treeNodes[nodePos]
        if forestAlive[currentComp] and forestDegree[currentComp] <= 1:
          totalLeafSlots += 1

  if badTreeCount == 0:
    return 0
  if badTreeCount == 1 and (isolatedVertexCount == 1 or isolatedEdgeCount == 1):
    return 2
  if badTreeCount == 2 and isolatedVertexCount == 2:
    return 3
  return (totalLeafSlots + 1) div 2
```

Each node enters `pruneQueue` at most once, and each forest edge is decremented at most once.
The three final guards cover the only simple-graph cases where `(totalLeafSlots + 1) div 2` is unattainable.

## Complexity

The table below gives time and space cost per phase for one test case with `N` islands and `M` routes.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(M)` | `O(1)` extra |
| Iterative Tarjan bridges | `O(N + M)` | `O(N + M)` |
| Two-edge-connected BFS | `O(N + M)` | `O(N)` |
| Forest build and prune | `O(N)` | `O(N)` |
| **Total per case** | **`O(N + M)`** | **`O(N + M)`** |

All arrays are fixed-size globals reused across test cases (`maxIslands = 100`, `maxHalfEdges = 2000`, `maxForestEdges = 200`).
A naive search over subsets of missing routes checks up to `2^(N*(N-1)/2)` graphs per case, while bridge contraction runs strictly linearly.
