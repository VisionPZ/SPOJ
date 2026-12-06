# ADALEMON — Ada and Lemon 1 (SPOJ)
<https://www.spoj.com/problems/ADALEMON/>

## Problem

Remove one leaf from an unlabelled tree and count how many different tree shapes can result. A leaf is a vertex of degree one, and a single isolated vertex counts as a leaf too. Two shapes are equal when some relabelling of vertices maps one onto the other. Removing the only vertex of a one-node tree leaves one empty tree, so the answer for one node is one.

The first input line gives `caseCount`. Each case gives `nodeCount`, then `nodeCount − 1` edges with endpoints from zero to `nodeCount − 1`. Print one answer per case.

| item | bound |
|---|---|
| cases | 1 to 100 |
| nodes per case | 1 to 3000, total at most 3000 |
| edge endpoints | 0 to `nodeCount − 1` |
| judge limit | 3000 ms, 1536 MB |

The input tree is always connected and acyclic.

Sample input:

```
5
4
0 1
0 2
0 3
4
0 1
1 3
3 2
6
0 2
1 2
2 3
3 5
3 4
7
1 2
0 1
2 3
2 4
3 5
6 5
9
0 1
1 2
2 3
3 4
4 5
2 6
3 7
4 8
```

Sample output:

```
1
1
1
3
4
```

## Idea

Deleting one leaf can move the tree's centroid by at most one step. Root the original tree at its one or two centroids and precompute a double 64-bit order-independent hash for every rooted subtree. For each leaf, walk upward to the centroid while updating only the hashes along that path in constant time per edge. Then read the canonical signature of the resulting tree at its one or two centroids and count distinct signatures.

## Why It Works

1. A one-node or two-node tree leaves exactly one shape after removing a leaf.
2. For three or more nodes, find the one or two centroids of the original tree and root them under `virtualRoot`.
3. Every rooted subtree gets two independent 64-bit hashes built from the sum and XOR of mixed child hashes, so child order never matters and updating one child takes constant time.
4. When the original tree has two centroids, deleting a leaf from one side leaves the opposite centroid as the unique centroid of the remaining tree.
5. When the original tree has one centroid, that centroid remains a centroid after deletion; a second centroid appears only when `nodeTotal` is odd and another direct child of the centroid already has size `(nodeTotal - 1) div 2`.
6. Counting distinct canonical signatures over all leaves gives the exact number of non-isomorphic remaining trees, even when two non-equivalent leaves yield isomorphic remainders.

These names carry the main values.

| term | meaning |
|---|---|
| `findCenters` | locates the one or two centroids of the tree |
| `virtualRoot` | extra root above the centroid or both centroids |
| `hashFirst`, `hashSecond` | pair of 64-bit order-independent subtree hashes |
| `halfChildren` | direct children of a single centroid with size `(nodeTotal - 1) div 2` |
| `uniqueShapes` | set of distinct canonical signatures of `T - leaf` |

The path update avoids rebuilding the whole tree for each leaf.

A trace on the seven-node sample tree with edges 1-2, 0-1, 2-3, 2-4, 3-5, 6-5:

| removed leaf | remaining degree sequence | distinct shape |
|---|---|---|
| 0 | 3, 2, 2, 1, 1, 1 (arm lengths 1, 1, 3) | shape A |
| 4 | 2, 2, 2, 2, 1, 1 (path of 6) | shape B |
| 6 | 3, 2, 2, 1, 1, 1 (arm lengths 1, 2, 2) | shape C |

All three leaves yield different tree shapes, so the count is three.

All hashes use unsigned 64-bit arithmetic with no floating point.

## Code

**Reader and hash mixers.** The parser reads integer tokens, and two splitmix-style mixers build order-independent subtree hashes.

```nim
import tables

const flushBlockBytes = 1 shl 17
const hashSeedA = 0x9e3779b97f4a7c15'u64
const hashSeedB = 0xbf58476d1ce4e5b9'u64
const hashSeedC = 0x94d049bb133111eb'u64
const hashSeedD = 0x243f6a8885a308d3'u64
const hashSeedE = 0x13198a2e03707344'u64
const hashSeedF = 0xa4093822299f31d0'u64

type
  TreeHash = array[4, uint64]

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

proc mixFirst(value: uint64): uint64 =
  var mixed = value + hashSeedA
  mixed = (mixed xor (mixed shr 30)) * hashSeedB
  mixed = (mixed xor (mixed shr 27)) * hashSeedC
  return mixed xor (mixed shr 31)

proc mixSecond(value: uint64): uint64 =
  var mixed = value + hashSeedD
  mixed = (mixed xor (mixed shr 30)) * hashSeedE
  mixed = (mixed xor (mixed shr 27)) * hashSeedF
  return mixed xor (mixed shr 31)

proc combineNodeFirst(sumPart: uint64, xorPart: uint64): uint64 =
  return mixFirst(sumPart xor (xorPart * hashSeedB) xor hashSeedD)

proc combineNodeSecond(sumPart: uint64, xorPart: uint64): uint64 =
  return mixSecond(sumPart xor (xorPart * hashSeedE) xor hashSeedA)

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Each node combines the sum and XOR of its mixed child hashes so swapping one child takes constant time.

**Adjacency storage and centroid search.** Flat linked arrays store the tree and locate its one or two centroids.

```nim
var edgeTarget: seq[int]
var edgeLink: seq[int]
var nodeHead: seq[int]
var edgeCursor = 0

proc resetEdges(nodeTotal: int) =
  edgeTarget = newSeq[int](2 * nodeTotal + 4)
  edgeLink = newSeq[int](2 * nodeTotal + 4)
  nodeHead = newSeq[int](nodeTotal + 1)
  for node in 0 .. nodeTotal:
    nodeHead[node] = -1
  edgeCursor = 0

proc addEdge(sourceNode, targetNode: int) =
  edgeTarget[edgeCursor] = targetNode
  edgeLink[edgeCursor] = nodeHead[sourceNode]
  nodeHead[sourceNode] = edgeCursor
  edgeCursor += 1

proc findCenters(nodeTotal: int): seq[int] =
  var walkParent = newSeq[int](nodeTotal)
  for node in 0 .. nodeTotal - 1:
    walkParent[node] = -1
  var walkOrder = newSeq[int]()
  walkParent[0] = -2
  walkOrder.add 0
  var walkCursor = 0
  while walkCursor < walkOrder.len:
    let node = walkOrder[walkCursor]
    var edgeIndex = nodeHead[node]
    while edgeIndex != -1:
      let neighbor = edgeTarget[edgeIndex]
      if walkParent[neighbor] == -1:
        walkParent[neighbor] = node
        walkOrder.add neighbor
      edgeIndex = edgeLink[edgeIndex]
    walkCursor += 1
  var subtreeSizes = newSeq[int](nodeTotal)
  for node in 0 .. nodeTotal - 1:
    subtreeSizes[node] = 1
  for orderPos in countdown(walkOrder.len - 1, 0):
    let node = walkOrder[orderPos]
    var edgeIndex = nodeHead[node]
    while edgeIndex != -1:
      let neighbor = edgeTarget[edgeIndex]
      if walkParent[neighbor] == node:
        subtreeSizes[node] += subtreeSizes[neighbor]
      edgeIndex = edgeLink[edgeIndex]
  var centers = newSeq[int]()
  for node in 0 .. nodeTotal - 1:
    var largestPart = nodeTotal - subtreeSizes[node]
    var edgeIndex = nodeHead[node]
    while edgeIndex != -1:
      let neighbor = edgeTarget[edgeIndex]
      if walkParent[neighbor] == node and subtreeSizes[neighbor] > largestPart:
        largestPart = subtreeSizes[neighbor]
      edgeIndex = edgeLink[edgeIndex]
    if largestPart <= nodeTotal div 2:
      centers.add node
  return centers
```

A centroid has no component larger than half the tree.

**Leaf-deletion hashing.** Precompute subtree hashes once, then update only the path from each leaf to its centroid.

```nim
proc countLeafShapes(nodeTotal: int): int =
  if nodeTotal <= 2:
    return 1
  let centers = findCenters(nodeTotal)
  let virtualRoot = nodeTotal
  addEdge(virtualRoot, centers[0])
  if centers.len == 2:
    addEdge(virtualRoot, centers[1])
  var rootedParent = newSeq[int](nodeTotal + 1)
  for node in 0 .. nodeTotal:
    rootedParent[node] = -1
  var rootedOrder = newSeq[int]()
  rootedParent[virtualRoot] = -2
  rootedOrder.add virtualRoot
  var orderCursor = 0
  while orderCursor < rootedOrder.len:
    let node = rootedOrder[orderCursor]
    var edgeIndex = nodeHead[node]
    while edgeIndex != -1:
      let neighbor = edgeTarget[edgeIndex]
      if rootedParent[neighbor] == -1:
        rootedParent[neighbor] = node
        rootedOrder.add neighbor
      edgeIndex = edgeLink[edgeIndex]
    orderCursor += 1
  var subtreeSizes = newSeq[int](nodeTotal + 1)
  var sumFirst = newSeq[uint64](nodeTotal + 1)
  var xorFirst = newSeq[uint64](nodeTotal + 1)
  var hashFirst = newSeq[uint64](nodeTotal + 1)
  var sumSecond = newSeq[uint64](nodeTotal + 1)
  var xorSecond = newSeq[uint64](nodeTotal + 1)
  var hashSecond = newSeq[uint64](nodeTotal + 1)
  for orderPos in countdown(rootedOrder.len - 1, 0):
    let node = rootedOrder[orderPos]
    var sizeAcc = 1
    var s1 = 0'u64
    var x1 = 0'u64
    var s2 = 0'u64
    var x2 = 0'u64
    var edgeIndex = nodeHead[node]
    while edgeIndex != -1:
      let neighbor = edgeTarget[edgeIndex]
      if rootedParent[neighbor] == node:
        sizeAcc += subtreeSizes[neighbor]
        s1 += mixFirst(hashFirst[neighbor])
        x1 = x1 xor mixFirst(hashFirst[neighbor] + hashSeedA)
        s2 += mixSecond(hashSecond[neighbor])
        x2 = x2 xor mixSecond(hashSecond[neighbor] + hashSeedD)
      edgeIndex = edgeLink[edgeIndex]
    subtreeSizes[node] = sizeAcc
    sumFirst[node] = s1
    xorFirst[node] = x1
    hashFirst[node] = combineNodeFirst(s1, x1)
    sumSecond[node] = s2
    xorSecond[node] = x2
    hashSecond[node] = combineNodeSecond(s2, x2)
  var halfChildren: seq[int] = @[]
  if centers.len == 1 and (nodeTotal mod 2 == 1):
    let halfTarget = (nodeTotal - 1) div 2
    var edgeIndex = nodeHead[centers[0]]
    while edgeIndex != -1:
      let neighbor = edgeTarget[edgeIndex]
      if rootedParent[neighbor] == centers[0] and subtreeSizes[neighbor] == halfTarget:
        halfChildren.add neighbor
      edgeIndex = edgeLink[edgeIndex]
  var uniqueShapes = initTable[TreeHash, bool]()
  for leaf in 0 .. nodeTotal - 1:
    if subtreeSizes[leaf] != 1:
      continue
    var current = leaf
    var parentNode = rootedParent[current]
    var curS1 = sumFirst[parentNode] - mixFirst(hashFirst[current])
    var curX1 = xorFirst[parentNode] xor mixFirst(hashFirst[current] + hashSeedA)
    var curH1 = combineNodeFirst(curS1, curX1)
    var curS2 = sumSecond[parentNode] - mixSecond(hashSecond[current])
    var curX2 = xorSecond[parentNode] xor mixSecond(hashSecond[current] + hashSeedD)
    var curH2 = combineNodeSecond(curS2, curX2)
    var topBranch = current
    current = parentNode
    parentNode = rootedParent[current]
    while parentNode != virtualRoot:
      curS1 = sumFirst[parentNode] - mixFirst(hashFirst[current]) + mixFirst(curH1)
      curX1 = xorFirst[parentNode] xor mixFirst(hashFirst[current] + hashSeedA) xor mixFirst(curH1 + hashSeedA)
      curH1 = combineNodeFirst(curS1, curX1)
      curS2 = sumSecond[parentNode] - mixSecond(hashSecond[current]) + mixSecond(curH2)
      curX2 = xorSecond[parentNode] xor mixSecond(hashSecond[current] + hashSeedD) xor mixSecond(curH2 + hashSeedD)
      curH2 = combineNodeSecond(curS2, curX2)
      topBranch = current
      current = parentNode
      parentNode = rootedParent[current]
    var signature: TreeHash
    if centers.len == 2:
      let otherCenter = if current == centers[0]: centers[1] else: centers[0]
      let mergedS1 = sumFirst[otherCenter] + mixFirst(curH1)
      let mergedX1 = xorFirst[otherCenter] xor mixFirst(curH1 + hashSeedA)
      let mergedS2 = sumSecond[otherCenter] + mixSecond(curH2)
      let mergedX2 = xorSecond[otherCenter] xor mixSecond(curH2 + hashSeedD)
      signature = [combineNodeFirst(mergedS1, mergedX1), combineNodeSecond(mergedS2, mergedX2), 0'u64, 0'u64]
    else:
      var secondCenter = -1
      for candidate in halfChildren:
        if candidate != topBranch:
          secondCenter = candidate
          break
      if secondCenter == -1:
        signature = [curH1, curH2, 0'u64, 0'u64]
      else:
        let splitS1 = curS1 - mixFirst(hashFirst[secondCenter])
        let splitX1 = curX1 xor mixFirst(hashFirst[secondCenter] + hashSeedA)
        let leftH1 = combineNodeFirst(splitS1, splitX1)
        let splitS2 = curS2 - mixSecond(hashSecond[secondCenter])
        let splitX2 = curX2 xor mixSecond(hashSecond[secondCenter] + hashSeedD)
        let leftH2 = combineNodeSecond(splitS2, splitX2)
        let rightH1 = hashFirst[secondCenter]
        let rightH2 = hashSecond[secondCenter]
        if leftH1 < rightH1 or (leftH1 == rightH1 and leftH2 <= rightH2):
          signature = [leftH1, leftH2, rightH1, rightH2]
        else:
          signature = [rightH1, rightH2, leftH1, leftH2]
    uniqueShapes[signature] = true
  return uniqueShapes.len
```

Walking upward from each leaf computes the exact centroid signature of the tree without that leaf.

**Case loop.** Each case builds its tree and writes one answer.

```nim
let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let nodeCount = nextInt(inputData, scanPos)
  resetEdges(nodeCount)
  for edgeIndex in 0 .. nodeCount - 2:
    let firstNode = nextInt(inputData, scanPos)
    let secondNode = nextInt(inputData, scanPos)
    addEdge(firstNode, secondNode)
    addEdge(secondNode, firstNode)
  let shapeCount = countLeafShapes(nodeCount)
  appendOutput($shapeCount)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

Each case reuses the same arrays with fresh sizes, and the final flush writes all answers.

## Complexity

Precomputing subtree hashes takes linear time, and each leaf walks at most the tree depth to its centroid.

| phase | time | space |
|---|---|---|
| input read | one pass over edges | one input string |
| centroid search | two walks over vertices | sizes and parents |
| subtree hashes | one bottom-up walk | linear hash arrays |
| leaf updates | one ancestor walk per leaf | signature table |
| output | one line per case | block buffer |

The sum of `N` across all test cases is at most 3000.

| measure | Big O |
|---|---|
| time | O(N · H) per case, where H is tree height (at most O(N²)) |
| space | O(N) |

Updating only the leaf-to-centroid path avoids re-hashing unchanged subtrees while staying exact for every leaf.
