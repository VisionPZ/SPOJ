# MKTHPATH — Kth Shortest Path (SPOJ)

<https://www.spoj.com/problems/MKTHPATH/>

## Problem

Find the k-th shortest directed path from a start node to a goal node, using no node twice. Paths rank first by total edge length, then by dictionary order of their node sequences.

The input holds datasets until five zeros. Each dataset gives node count, edge count, rank, start, and goal, then one line per directed edge. Output the node sequence with hyphens, or `None` when fewer than k paths exist.

| item | bound |
|---|---|
| nodes `n` | 2 to 50 |
| edges `m` | 0 to n(n-1) |
| requested rank `k` | 1 to 200 |
| edge length | 1 to 10000 |
| judge limit | 600 ms, 1536 MB |

The rank bound drives the design, since the answer needs only the first k paths.

Sample input:

```
5 20 10 1 5
1 2 1
1 3 2
1 4 1
1 5 3
2 1 1
2 3 1
2 4 2
2 5 2
3 1 1
3 2 2
3 4 1
3 5 1
4 1 1
4 2 1
4 3 1
4 5 2
5 1 1
5 2 1
5 3 1
5 4 1
4 6 1 1 4
2 4 2
1 3 2
1 2 1
1 4 3
2 3 1
3 4 1
3 3 5 1 3
1 2 1
2 3 1
1 3 1
0 0 0 0 0
```

Sample output:

```
1-2-4-3-5
1-2-3-4
None
```

## Idea

Grow paths one edge at a time, smallest estimated total first, like pulling slips from a sorted pile where each slip also shows the distance still to go. This is A* enumeration: the priority queue orders a partial path by the cost so far plus the shortest distance from its endpoint to the goal, prefers complete paths on ties, then compares node sequences.

Store each partial path as a flat node sequence of at most 50 entries, so the lexicographic comparison reads it directly. A bit mask rejects any path that would visit a node twice.

A shortest-distance map to the goal bounds every partial path, so dead-end detours stay near the bottom of the heap. Complete paths of one cost are collected, sorted, and counted before the next cost level starts.

## Why It Works

1. Every edge has positive length, so extending a path always increases its total.
2. A partial path is popped before all of its extensions, since its length is smaller.
3. Complete paths of one cost are sorted by node sequence, matching the required tie break.
4. The bit mask keeps every store path simple, as the statement requires.
5. The first time the goal is reached gives the shortest path; the k-th time gives the k-th path.

| term | meaning |
|---|---|
| `pathStarts` | offset of each stored path sequence |
| `pathLengths` | node count of each stored path |
| `pathSequences` | flat storage of every path's node sequence |
| `pathMasks` | bit set of nodes already present in a path |
| `distanceToGoal` | shortest remaining length from each node |

The term table names the structures that keep path growth cheap.

A worked example from the sample ranks the first paths of the first dataset:

```
length 3: 1-2-3-5, 1-2-5, 1-3-5, 1-4-3-5, 1-4-5, 1-5
length 4: 1-4-2-3-5, 1-4-2-5
length 5: 1-2-3-4-5, 1-2-4-3-5
rank 10 lands on 1-2-4-3-5, matching the sample
```

Equal lengths follow node order, so the path starting 1-2-3 comes before the one starting 1-2-4.

## Code

**Input and scanning.** One pass loads all datasets, and a hand scanner reads the integers.

```nim
const flushBlockBytes = 1 shl 17
const maxNodes = 50
const unreachableCost = 1000000000

type
  HeapItem = object
    cost: int
    estimate: int
    node: int
    pathId: int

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

All input items in this problem are non-negative.
A heap item names a path record instead of holding the sequence.
Loading the input once keeps parsing separate from the search.

**Buffered output.** Answer lines collect in a single string.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The buffer writes in large blocks, not once per dataset.
A final write drains the remaining text.

**Path records and heap order.** Flat sequences and bit masks describe every partial path.

```nim
var edgeWeights: array[maxNodes + 1, array[maxNodes + 1, int]]
var distanceToGoal: array[maxNodes + 1, int]
var goalNode = 0
var nodeCount = 0
var pathStarts = newSeq[int](0)
var pathLengths = newSeq[int](0)
var pathSequences = newSeq[int](0)
var pathMasks = newSeq[uint64](0)

proc lexLessPath(firstId: int, secondId: int): bool =
  let firstStart = pathStarts[firstId]
  let secondStart = pathStarts[secondId]
  let firstLength = pathLengths[firstId]
  let secondLength = pathLengths[secondId]
  let commonLength = min(firstLength, secondLength)
  var position = 0
  while position < commonLength:
    let firstValue = pathSequences[firstStart + position]
    let secondValue = pathSequences[secondStart + position]
    if firstValue != secondValue:
      return firstValue < secondValue
    position += 1
  return firstLength <= secondLength

proc comparePathOrder(firstId: int, secondId: int): int =
  let firstStart = pathStarts[firstId]
  let secondStart = pathStarts[secondId]
  let firstLength = pathLengths[firstId]
  let secondLength = pathLengths[secondId]
  let commonLength = min(firstLength, secondLength)
  var position = 0
  while position < commonLength:
    let firstValue = pathSequences[firstStart + position]
    let secondValue = pathSequences[secondStart + position]
    if firstValue != secondValue:
      if firstValue < secondValue:
        return -1
      return 1
    position += 1
  if firstLength < secondLength:
    return -1
  if firstLength > secondLength:
    return 1
  return 0

proc heapLess(firstItem: HeapItem, secondItem: HeapItem): bool =
  if firstItem.estimate != secondItem.estimate:
    return firstItem.estimate < secondItem.estimate
  let firstIsGoal = firstItem.node == goalNode
  let secondIsGoal = secondItem.node == goalNode
  if firstIsGoal != secondIsGoal:
    return firstIsGoal
  if firstItem.cost != secondItem.cost:
    return firstItem.cost < secondItem.cost
  return lexLessPath(firstItem.pathId, secondItem.pathId)
```

A new record copies its parent's sequence and appends one node.
The heap compares the estimated total, prefers goal paths on ties, then compares node sequences.
Bit masks make the repeated-node check a single operation.

**Heap operations.** A binary heap keeps the next path ready.

```nim
proc pushItem(heap: var seq[HeapItem], item: HeapItem) =
  heap.add item
  var index = heap.len - 1
  while index > 0:
    let parentIndex = (index - 1) div 2
    if heapLess(heap[index], heap[parentIndex]):
      swap heap[index], heap[parentIndex]
      index = parentIndex
    else:
      break

proc popItem(heap: var seq[HeapItem]): HeapItem =
  result = heap[0]
  let lastIndex = heap.len - 1
  heap[0] = heap[lastIndex]
  heap.setLen(lastIndex)
  var index = 0
  while true:
    let leftChild = 2 * index + 1
    let rightChild = leftChild + 1
    var smallestIndex = index
    if leftChild < heap.len and heapLess(heap[leftChild], heap[smallestIndex]):
      smallestIndex = leftChild
    if rightChild < heap.len and heapLess(heap[rightChild], heap[smallestIndex]):
      smallestIndex = rightChild
    if smallestIndex == index:
      break
    swap heap[index], heap[smallestIndex]
    index = smallestIndex
```

Sift-up restores order after an insertion.
Sift-down restores order after removing the minimum.
Each operation touches one root-to-leaf branch of the heap.

**Goal distances and output.** Reverse Dijkstra prunes paths that cannot finish.

```nim
proc findGoalDistances() =
  var visited: array[maxNodes + 1, bool]
  for node in 1 .. nodeCount:
    distanceToGoal[node] = unreachableCost
    visited[node] = false
  distanceToGoal[goalNode] = 0
  for step in 1 .. nodeCount:
    var chosenNode = 0
    var bestDistance = unreachableCost
    for node in 1 .. nodeCount:
      if not visited[node] and distanceToGoal[node] < bestDistance:
        bestDistance = distanceToGoal[node]
        chosenNode = node
    if chosenNode == 0:
      break
    visited[chosenNode] = true
    for predecessor in 1 .. nodeCount:
      let edgeLength = edgeWeights[predecessor][chosenNode]
      if edgeLength > 0 and not visited[predecessor]:
        let candidate = bestDistance + edgeLength
        if candidate < distanceToGoal[predecessor]:
          distanceToGoal[predecessor] = candidate

proc appendPathFromId(pathId: int) =
  let pathStart = pathStarts[pathId]
  let pathLength = pathLengths[pathId]
  var pathText = ""
  for position in 0 .. pathLength - 1:
    if position > 0:
      pathText.add '-'
    pathText.add $pathSequences[pathStart + position]
  appendOutput(pathText)
  outputBuffer.add '\n'
```

The reverse pass scans the transposed edges from the goal.
Nodes with no route to the goal are skipped during expansion.
The stored sequence already runs from start to goal.

**Path enumeration.** Each pop either records a finished path or extends it.

```nim
while true:
    let leftChild = 2 * index + 1
    let rightChild = leftChild + 1
    var smallestIndex = index
    if leftChild < heap.len and heapLess(heap[leftChild], heap[smallestIndex]):
      smallestIndex = leftChild
    if rightChild < heap.len and heapLess(heap[rightChild], heap[smallestIndex]):
      smallestIndex = rightChild
    if smallestIndex == index:
      break
    swap heap[index], heap[smallestIndex]
    index = smallestIndex

proc findGoalDistances() =
  var visited: array[maxNodes + 1, bool]
  for node in 1 .. nodeCount:
    distanceToGoal[node] = unreachableCost
    visited[node] = false
  distanceToGoal[goalNode] = 0
  for step in 1 .. nodeCount:
    var chosenNode = 0
    var bestDistance = unreachableCost
    for node in 1 .. nodeCount:
      if not visited[node] and distanceToGoal[node] < bestDistance:
        bestDistance = distanceToGoal[node]
        chosenNode = node
    if chosenNode == 0:
      break
    visited[chosenNode] = true
    for predecessor in 1 .. nodeCount:
      let edgeLength = edgeWeights[predecessor][chosenNode]
      if edgeLength > 0 and not visited[predecessor]:
        let candidate = bestDistance + edgeLength
        if candidate < distanceToGoal[predecessor]:
          distanceToGoal[predecessor] = candidate

proc appendPathFromId(pathId: int) =
  let pathStart = pathStarts[pathId]
  let pathLength = pathLengths[pathId]
  var pathText = ""
  for position in 0 .. pathLength - 1:
    if position > 0:
      pathText.add '-'
    pathText.add $pathSequences[pathStart + position]
  appendOutput(pathText)
  outputBuffer.add '\n'

while true:
  let datasetNodes = nextInt(inputData, scanPos)
  let datasetEdges = nextInt(inputData, scanPos)
  let wantedRank = nextInt(inputData, scanPos)
  let startNode = nextInt(inputData, scanPos)
  goalNode = nextInt(inputData, scanPos)
  if datasetNodes == 0 and datasetEdges == 0 and wantedRank == 0 and
     startNode == 0 and goalNode == 0:
    break
  nodeCount = datasetNodes
  for fromNode in 1 .. nodeCount:
    for toNode in 1 .. nodeCount:
      edgeWeights[fromNode][toNode] = 0
  for edgeIndex in 0 .. datasetEdges - 1:
    let fromNode = nextInt(inputData, scanPos)
    let toNode = nextInt(inputData, scanPos)
    let edgeLength = nextInt(inputData, scanPos)
    edgeWeights[fromNode][toNode] = edgeLength
  findGoalDistances()
  pathStarts.setLen(0)
  pathLengths.setLen(0)
  pathSequences.setLen(0)
  pathMasks.setLen(0)
  pathStarts.add 0
  pathLengths.add 1
  pathSequences.add startNode
  pathMasks.add uint64(1) shl uint64(startNode)
  var heap = newSeq[HeapItem](0)
  pushItem(heap, HeapItem(cost: 0, estimate: distanceToGoal[startNode],
                          node: startNode, pathId: 0))
  var foundCount = 0
  var collectedPaths = newSeq[int](0)
  var blockCost = 0
  var blockActive = false
  var answerPathId = -1
  while heap.len > 0 and answerPathId < 0:
    let currentItem = popItem(heap)
    if currentItem.node == goalNode:
      if not blockActive:
        blockActive = true
        blockCost = currentItem.cost
      collectedPaths.add currentItem.pathId
    else:
      for neighbour in 1 .. nodeCount:
        let edgeLength = edgeWeights[currentItem.node][neighbour]
        if edgeLength == 0 or distanceToGoal[neighbour] >= unreachableCost:
          continue
        let neighbourBit = uint64(1) shl uint64(neighbour)
        if (pathMasks[currentItem.pathId] and neighbourBit) != 0:
          continue
        let newPathId = pathStarts.len
        let newCost = currentItem.cost + edgeLength
        let parentStart = pathStarts[currentItem.pathId]
        let parentLength = pathLengths[currentItem.pathId]
        pathStarts.add pathSequences.len
        pathLengths.add parentLength + 1
        for offset in 0 .. parentLength - 1:
          pathSequences.add pathSequences[parentStart + offset]
        pathSequences.add neighbour
        pathMasks.add pathMasks[currentItem.pathId] or neighbourBit
        pushItem(heap, HeapItem(cost: newCost,
                                estimate: newCost + distanceToGoal[neighbour],
                                node: neighbour, pathId: newPathId))
    if blockActive and (heap.len == 0 or heap[0].estimate > blockCost):
      sort(collectedPaths, comparePathOrder)
      if foundCount + collectedPaths.len >= wantedRank:
        answerPathId = collectedPaths[wantedRank - foundCount - 1]
      else:
        foundCount += collectedPaths.len
        collectedPaths.setLen 0
        blockActive = false
  if answerPathId >= 0:
    appendPathFromId(answerPathId)
  else:
    appendOutput("None")
    outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

The search stops once the k-th goal path is finalized.
A reached goal is not expanded, so every recorded path is complete.
A dataset with too few paths prints the single word `None`.

## Complexity

The heap expands only paths shorter than the k-th answer.

| phase | time | space |
|---|---|---|
| input read | one pass over edge lines | input string |
| reverse Dijkstra | O(n^2) per dataset | distance array |
| path search | one expansion per popped partial path | path records and heap |
| output | one block flush per 128 KiB | output buffer |

The phase table shows that the rank bound limits the search.

| measure | Big O |
|---|---|
| time | O(k * (m log k + n)) for typical graphs |
| space | O(number of expanded path records) |

Enumerating every simple path can take exponential time, while best-first search stops after the k-th goal path.
