# AR2015PC — Terrorists (SPOJ)

<https://www.spoj.com/problems/AR2015PC/>

## Problem

A road network has N intersections and M roads, where M is close to N. Terrorists travel along shortest routes from a meeting point to a destination. Answer many such route queries per test case.

The first line holds the test count. Each case starts with N, M and Q, then M roads given as U, V and D, then Q query pairs. Print `Case x:` followed by one distance per query.

| item | bound |
|---|---|
| test cases | 1 to 5 |
| intersections N | 1 to 100000 |
| roads M | N-1 to N+50 |
| queries Q | 1 to 50000 |
| road length | 1 to 1000000000 |
| judge limit | 1000 ms, 1536 MB |

The small excess of roads over a tree shapes the algorithm.

Sample input:

```
1
7 9 5
7 6 6114
5 3 5473
2 4 2601
5 4 8525
7 3 291
2 7 3363
1 6 399
6 4 4477
1 7 3075
6 3
4 4
3 1
2 3
7 3
```

Sample output:

```
Case 1:
3765
0
3366
3654
291
```

## Idea

Think of the roads as a tree with a handful of express lines. A shortest route either stays on the tree or leaves it through an endpoint of an express line, and only those endpoints matter.

The program keeps one spanning tree and at most 51 extra roads. It condenses the network to the endpoints of the extra roads, connects every pair by their tree distance, and runs Floyd-Warshall on that small graph. A second tree pass builds the distance from every endpoint to every intersection. Each query then compares the pure tree route with every route that ends at an endpoint.

Running a shortest-path search from every query source would repeat the same tree work thousands of times. The compressed graph and the two tree passes share that work across all queries.

## Why It Works

1. Union-find builds a spanning tree while reading roads; every rejected road is an extra road.
2. A shortest route that uses no extra road is the tree distance.
3. Otherwise take the last extra-road endpoint q on the route; the rest of the route from q to the target is a pure tree path.
4. The part before q starts with a pure tree path to the first endpoint p, followed by a shortest route between endpoints.
5. Floyd-Warshall on the endpoints, with tree distances as edges and extra roads as cheaper edges, gives every endpoint-to-endpoint distance.
6. A two-pass tree sweep gives the distance from every endpoint to every intersection.
7. The minimum over all q of `endpointBest[q][source] + treeDistance[q][target]` is the best route that uses an extra road.

| item | meaning |
|---|---|
| `specialNodes` | endpoints of the extra roads |
| `specialDistances` | shortest distance between every pair of endpoints |
| `plainDistances` | tree distance from each endpoint to every intersection |
| `sourceBest` | best endpoint route from one query source |

The sample query 6 to 3 uses road 6-1 of length 399, the extra road 1-7 of length 3075, and the tree road 7-3 of length 291. The total is 3765, which beats the pure tree route.

## Code

**Input and scanner.** The reader loads all tokens and parses integers by hand.

```nim
const flushBlockBytes = 1 shl 17
const infinityDistance = int64(1 shl 60)
const specialBlock = 8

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

The hand scanner skips arbitrary spacing.
All road values are nonnegative, so no sign branch is needed.
Reading stdin once keeps the parse linear.

**Tree build.** Union-find separates tree roads from extra roads.

```nim
  var treeHead = newSeq[int](nodeCount + 1)
  var nodeIndex = 1
  while nodeIndex <= nodeCount:
    treeHead[nodeIndex] = -1
    nodeIndex += 1
  var treeTo = newSeq[int](2 * max(0, nodeCount - 1))
  var treeNext = newSeq[int](2 * max(0, nodeCount - 1))
  var treeWeight = newSeq[int](2 * max(0, nodeCount - 1))
  var unionParent = newSeq[int](nodeCount + 1)
  nodeIndex = 1
  while nodeIndex <= nodeCount:
    unionParent[nodeIndex] = nodeIndex
    nodeIndex += 1

  var extraFrom = newSeq[int](0)
  var extraTo = newSeq[int](0)
  var extraWeight = newSeq[int](0)
  var treeEdgeCount = 0

  proc findRoot(startNode: int): int =
    var currentNode = startNode
    while unionParent[currentNode] != currentNode:
      unionParent[currentNode] = unionParent[unionParent[currentNode]]
      currentNode = unionParent[currentNode]
    return currentNode
```

Every accepted road joins two components.
Every rejected road becomes one compact shortcut.
The tree stores both directions of each accepted road.

**Tree distance.** An Euler tour plus a sparse table answers a tree distance in constant time.

```nim
  proc treeDistance(firstNode: int, secondNode: int): int64 =
    var leftPosition = firstOccurrence[firstNode]
    var rightPosition = firstOccurrence[secondNode]
    if leftPosition > rightPosition:
      swap leftPosition, rightPosition
    let spanLevel = logValues[rightPosition - leftPosition + 1]
    let leftMinimum = rmqTable[spanLevel][leftPosition]
    let rightMinimum = rmqTable[spanLevel][rightPosition - (1 shl spanLevel) + 1]
    var meetingNode = eulerNodes[leftMinimum]
    if eulerDepths[rightMinimum] < eulerDepths[leftMinimum]:
      meetingNode = eulerNodes[rightMinimum]
    return rootDistances[firstNode] + rootDistances[secondNode] - 2 * rootDistances[meetingNode]
```

The sparse table stores the position of the shallowest Euler entry.
The lowest common ancestor is the shallower of two overlapping blocks.
Root distances turn the ancestor into a weighted distance.

**Compressed graph.** Floyd-Warshall runs on the endpoints of the extra roads.

```nim
  var middleSpecial = 0
  while middleSpecial < specialCount:
    var fromSpecial = 0
    while fromSpecial < specialCount:
      let firstLeg = specialDistances[fromSpecial * specialCount + middleSpecial]
      if firstLeg < infinityDistance:
        var toSpecial = 0
        while toSpecial < specialCount:
          let candidateDistance = firstLeg + specialDistances[middleSpecial * specialCount + toSpecial]
          if candidateDistance < specialDistances[fromSpecial * specialCount + toSpecial]:
            specialDistances[fromSpecial * specialCount + toSpecial] = candidateDistance
          toSpecial += 1
      fromSpecial += 1
    middleSpecial += 1
```

The matrix starts with pure tree distances between endpoints.
Every extra road lowers its two endpoint entries.
Floyd-Warshall closes the matrix under all endpoint routes.

**Tree pass and answers.** One node-major sweep builds endpoint-to-node distances, then each query compares candidates.

```nim
  var orderPosition = orderLength - 1
  while orderPosition > 0:
    let currentNode = traversalOrder[orderPosition]
    let parentNode = parentNodes[currentNode]
    if parentNode != 0:
      let edgeLength = int64(parentWeights[currentNode])
      let currentBase = (currentNode - 1) * specialCount
      let parentBase = (parentNode - 1) * specialCount
      var distanceSpecial = 0
      while distanceSpecial < specialCount:
        let candidateDistance = plainDistances[currentBase + distanceSpecial] + edgeLength
        if candidateDistance < plainDistances[parentBase + distanceSpecial]:
          plainDistances[parentBase + distanceSpecial] = candidateDistance
        distanceSpecial += 1
    orderPosition -= 1
  orderPosition = 1
  while orderPosition < orderLength:
    let currentNode = traversalOrder[orderPosition]
    let parentNode = parentNodes[currentNode]
    if parentNode != 0:
      let edgeLength = int64(parentWeights[currentNode])
      let currentBase = (currentNode - 1) * specialCount
      let parentBase = (parentNode - 1) * specialCount
      var distanceSpecial = 0
      while distanceSpecial < specialCount:
        let candidateDistance = plainDistances[parentBase + distanceSpecial] + edgeLength
        if candidateDistance < plainDistances[currentBase + distanceSpecial]:
          plainDistances[currentBase + distanceSpecial] = candidateDistance
        distanceSpecial += 1
    orderPosition += 1

  var sourceBest = newSeq[int64](sourceList.len * specialCount)
  var sourceIndex = 0
  while sourceIndex < sourceList.len:
    let sourceNode = sourceList[sourceIndex]
    let sourceBase = (sourceNode - 1) * specialCount
    var targetSpecial = 0
    while targetSpecial < specialCount:
      var bestDistance = infinityDistance
      var innerSpecial = 0
      while innerSpecial < specialCount:
        let candidateDistance = specialDistances[innerSpecial * specialCount + targetSpecial] +
          plainDistances[sourceBase + innerSpecial]
        if candidateDistance < bestDistance:
          bestDistance = candidateDistance
        innerSpecial += 1
      sourceBest[sourceIndex * specialCount + targetSpecial] = bestDistance
      targetSpecial += 1
    sourceIndex += 1
```

The down pass pushes endpoint distances toward the root.
The up pass pushes them into every subtree.
The source table combines endpoint routes with the source row.

**Query loop.** Each query compares the tree route with every endpoint route.

```nim
  queryIndex = 0
  while queryIndex < queryCount:
    let meetNode = queryMeet[queryIndex]
    let targetNode = queryTarget[queryIndex]
    let sourcePosition = nodeToSource[meetNode]
    var answer = treeDistance(meetNode, targetNode)
    var specialIndex = 0
    let targetBase = (targetNode - 1) * specialCount
    while specialIndex < specialCount:
      let candidateDistance = sourceBest[sourcePosition * specialCount + specialIndex] +
        plainDistances[targetBase + specialIndex]
      if candidateDistance < answer:
        answer = candidateDistance
      specialIndex += 1
    appendOutput($answer)
    outputBuffer.add '\n'
    queryIndex += 1
```

Distances stay in 64 bits because the largest path is 10 to the 14.
The direct tree route seeds the answer.
Every endpoint offers one more candidate.

## Complexity

The tree work is linear plus one sparse-table build, and the compact graph is at most 102 nodes.

| phase | time | space |
| --- | --- | --- |
| input read | one pass over roads and queries | one input string |
| tree build | near-linear union-find | two adjacency arrays |
| Euler and sparse table | O(N log N) | O(N log N) |
| Floyd-Warshall | O(K cubed), K at most 102 | K squared distances |
| endpoint tree pass | O(K N) | K by N distances |
| queries | O(Q K) | source tables |

| measure | Big O |
| --- | --- |
| time | O(N log N + K cubed + K N + Q K) |
| space | O(N log N + K N) |

Running Dijkstra from every query source would replace K with N and miss the near-tree structure.

The compact endpoint graph keeps the expensive search on at most 102 nodes.
