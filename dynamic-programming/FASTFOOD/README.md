# FASTFOOD — Fast Food Restaurant (SPOJ)

https://www.spoj.com/problems/FASTFOOD/

## Problem

You have a connected, undirected road map of `N` locations and `M` positive-weight roads, plus three distinct apartments `A`, `B`, and `C`.
A location `p` is bad when some location `q` sits strictly closer to all three apartments than `p`.
Otherwise, location `p` is good, and you answer `T` queries `Q` with `YES` for good or `NO` for bad.

Each road connects nodes `X` and `Y` with length `Z`, and each node touches at most five roads.
The limits are `N <= 100000`, `1 <= Z <= 10000`, and `T <= 10000`.
Input ends with `T` query lines, and output prints one `YES` or `NO` line per query.

## Idea

Three single-source Dijkstra runs compute every node's shortest distance triple `(distA, distB, distC)`.
The task then reduces to 3D strict dominance: mark node `p` bad if some node `q` has smaller values on all three coordinates.

Sort all nodes by `distA` ascending and process equal `distA` values together as one batch.
Coordinate-compress `distB` into ranks `1` through `rankCount`, and keep a Fenwick tree storing prefix minima of `distC`.
For each batch, query every node against `nodeRankB - 1` first, then insert the entire batch into the Fenwick tree.

The table below lists each node's shortest distances and answer for the sample map.

| Node | `distA` | `distB` | `distC` | Answer | Strictly closer nodes |
| ---: | ---: | ---: | ---: | :--- | :--- |
| 1 | 8 | 16 | 9 | NO | 4, 6, 7 |
| 2 | 0 | 8 | 9 | YES | none |
| 3 | 12 | 12 | 4 | NO | 4, 9 |
| 4 | 6 | 7 | 3 | YES | none |
| 5 | 8 | 0 | 8 | YES | none |
| 6 | 5 | 3 | 5 | YES | none |
| 7 | 7 | 4 | 7 | NO | 6 |
| 8 | 14 | 11 | 6 | NO | 4, 6, 9 |
| 9 | 9 | 8 | 0 | YES | none |

Node 1 gets `NO` because nodes 4, 6, and 7 beat it on all three distances, while apartment 2 stays `YES`.

## Why It Works

Before scanning a `distA` batch, the Fenwick tree holds only nodes whose `distA` is strictly smaller than the current batch.
Querying `nodeRankB - 1` inspects only inserted nodes whose compressed `distB` rank is strictly smaller than the query node's rank.
If `bitQuery(fenwick, nodeRankB - 1) < distC[nodeId]`, at least one inserted node beats the query node on all three distances.

The converse holds by the same invariant.
Any node `q` dominating `p` has strictly smaller `distA`, so `q` enters the tree before `p`'s batch starts.
Its rank is at most `rankB[p] - 1`, so the prefix minimum at `rankB[p] - 1` stays at most `distC[q] < distC[p]`.

Updating the tree only after querying the whole batch blocks equal-`distA` ties from dominating each other.
Assigning the same `rankB` to equal `distB` values and querying `nodeRankB - 1` blocks equal-`distB` ties.
Using strict `<` against `distC[nodeId]` blocks equal-`distC` ties, so self-comparison and identical triples never produce false `NO` answers.

## Code

The solution reads all stdin into one string buffer, parses positive integers with `nextInt`, and writes answers through a buffered `outputBuffer`.
`runDijkstra` stores `(distance shl NodeShift) or nodeId` in a binary min-heap backed by `seq[int64]`.
Because `NodeShift` is `18` and `N <= 100000`, every node fits inside the low bits while maximum distances stay far below `int64` overflow.

```nim
proc runDijkstra(
  sourceNode: int,
  nodeCount: int,
  headEdge: seq[int32],
  edgeTo: seq[int32],
  edgeWeight: seq[int32],
  edgeNext: seq[int32],
  distances: var seq[int64],
  minHeap: var seq[int64]
) =
  for i in 1 .. nodeCount:
    distances[i] = InfDist
  distances[sourceNode] = 0
  var heapSize = 1
  minHeap[0] = int64(sourceNode)
  while heapSize > 0:
    let topEntry = minHeap[0]
    dec heapSize
    if heapSize > 0:
      let lastEntry = minHeap[heapSize]
      var parentIndex = 0
      while true:
        let leftChild = (parentIndex shl 1) + 1
        if leftChild >= heapSize:
          break
        var bestChild = leftChild
        let rightChild = leftChild + 1
        if rightChild < heapSize and minHeap[rightChild] < minHeap[leftChild]:
          bestChild = rightChild
        if lastEntry <= minHeap[bestChild]:
          break
        minHeap[parentIndex] = minHeap[bestChild]
        parentIndex = bestChild
      minHeap[parentIndex] = lastEntry
    let currentDist = topEntry shr NodeShift
    let currentNode = int(topEntry and NodeMask)
    if currentDist != distances[currentNode]:
      continue
    var edgeIndex = int(headEdge[currentNode])
    while edgeIndex != -1:
      let neighborNode = int(edgeTo[edgeIndex])
      let candidateDist = currentDist + int64(edgeWeight[edgeIndex])
      if candidateDist < distances[neighborNode]:
        distances[neighborNode] = candidateDist
        if heapSize == minHeap.len:
          minHeap.setLen(minHeap.len * 2)
        let newEntry = (candidateDist shl NodeShift) or int64(neighborNode)
        var childIndex = heapSize
        inc heapSize
        while childIndex > 0:
          let parentIndex = (childIndex - 1) shr 1
          if minHeap[parentIndex] <= newEntry:
            break
          minHeap[childIndex] = minHeap[parentIndex]
          childIndex = parentIndex
        minHeap[childIndex] = newEntry
      edgeIndex = int(edgeNext[edgeIndex])
```

`sortNodesByDist` orders node indices by an 8-bit least-significant-digit radix sort with zero recursion.
`bitQuery` and `bitUpdate` maintain prefix minima over compressed `distB` ranks in `fenwick`.

```nim
proc bitUpdate(fenwick: var seq[int64], startIndex: int, rankCount: int, distValue: int64) =
  var treeIndex = startIndex
  while treeIndex <= rankCount:
    if distValue < fenwick[treeIndex]:
      fenwick[treeIndex] = distValue
    treeIndex += treeIndex and (-treeIndex)

proc bitQuery(fenwick: seq[int64], startIndex: int): int64 =
  var bestValue = InfDist
  var treeIndex = startIndex
  while treeIndex > 0:
    if fenwick[treeIndex] < bestValue:
      bestValue = fenwick[treeIndex]
    treeIndex -= treeIndex and (-treeIndex)
  result = bestValue
```

`main` runs the batched sweep across `orderByA`, marking `isBad[nodeId]` for every strictly dominated location before answering all `queryCount` queries.

```nim
  var isBad = newSeq[bool](nodeCount + 1)
  var groupPos = 0
  while groupPos < nodeCount:
    let currentDistA = distA[int(orderByA[groupPos])]
    var groupEnd = groupPos + 1
    while groupEnd < nodeCount and distA[int(orderByA[groupEnd])] == currentDistA:
      inc groupEnd
    for i in groupPos ..< groupEnd:
      let nodeId = int(orderByA[i])
      let nodeRankB = int(rankB[nodeId])
      if nodeRankB > 1 and bitQuery(fenwick, nodeRankB - 1) < distC[nodeId]:
        isBad[nodeId] = true
    for i in groupPos ..< groupEnd:
      let nodeId = int(orderByA[i])
      bitUpdate(fenwick, int(rankB[nodeId]), rankCount, distC[nodeId])
    groupPos = groupEnd
```

Each query looks up `isBad[queryNode]` in constant time and appends `NO` or `YES` to `outputBuffer`.

## Complexity

Total time is `O((N + M) log N + T)`, and total memory is `O(N + M)`.
The table below lists each phase's cost and space bound.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and graph build | `O(N + M)` | `O(N + M)` |
| Three Dijkstra runs | `O((N + M) log N)` | `O(N + M)` |
| Radix sorts and `rankB` compression | `O(N)` for bounded `int32`-range distances | `O(N)` |
| Batched Fenwick sweep | `O(N log N)` | `O(N)` |
| Query output | `O(T)` | `O(1)` buffer |

With degree at most five, `M <= 2.5 * N`, so every phase scales cleanly to `N = 100000` and `T = 10000`.
