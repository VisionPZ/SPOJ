# COT5 — Count on a treap (SPOJ)

<https://www.spoj.com/problems/COT5/>

## Problem

Maintain a max-treap ordered by key and heap-ordered by weight; answer the edge distance between the nodes with two queried keys after insertions and deletions. Keys and weights never repeat, and deletions always name a node that exists.

| item | bound |
|---|---|
| operations N | 1 to 200000 |
| keys and weights | 1 to 2147483647 |
| op 0 | insert key and weight |
| op 1 | delete key |
| op 2 | print distance between two keys |
| judge limit | 1220 ms, 1536 MB |

Treap shape follows the given weights, so the parent of a node changes during rotations.

Sample input:

```
12
0 4 17535
0 10 38964
0 2 21626
0 1 61321
2 1 10
2 10 4
1 10
1 1
0 8 42634
2 8 4
2 8 2
2 4 2
```

Sample output:

```
1
2
2
1
1
```

## Idea

Read the treap as a skyline: a node is visible from a key only when every weight between them is smaller. That is the key to the whole problem.

A max-treap is the Cartesian tree of the active (key, weight) pairs. Its in-order walk is sorted by key, and its heap order makes the heaviest node the root. The lowest common ancestor of two keys is the heaviest active node between them. The depth of a node is the number of record weights seen when walking left plus the number seen when walking right.

A segment tree over the compressed keys stores three values per segment: the maximum weight, the number of prefix records, and the number of suffix records. A record query descends one path, so a depth query costs O(log² N). Insert, delete and range maximum cost the same. A parent-pointer walk would cost O(treap height), which is O(N) for a legal chain of increasing weights.

## Why It Works

1. A max-treap is the Cartesian tree of its key-ordered sequence: in-order gives sorted keys, and the heap rule makes every subtree root the maximum weight in that key range.
2. Therefore the lowest common ancestor of two keys is the maximum-weight active node in the closed key interval between them.
3. The ancestors of a node on its left are exactly the suffix records of the keys before it that exceed its own weight; the right side is symmetric.
4. A segment tree node stores `maxWeight` plus the number of prefix records and suffix records in its segment. The count above a threshold is found by descending only the side that can still beat the threshold.
5. The distance is `depth(first) + depth(second) - 2 * depth(lca)`.

| term | meaning |
|---|---|
| `maxWeight` | largest weight in the segment, zero when empty |
| `bestPosition` | compressed key index of that maximum |
| `prefixRecordCount` | prefix maxima inside the segment |
| `suffixRecordCount` | suffix maxima inside the segment |
| `calcPrefix` | prefix records above a threshold, one descent |
| `calcSuffix` | suffix records above a threshold, one descent |

The sample's first four inserts are keys 1, 2, 4 and 10 with weights 61321, 21626, 17535 and 38964. Key 1 is the root because its weight is largest. Key 10 is its right child, key 2 is the left child of 10, and key 4 is the right child of 2. The depths are 0, 1, 3 and 1. For the query 10 to 4 the heaviest node in [4, 10] is 10, so the answer is 1 + 3 - 2 * 1 = 2. For 1 to 10 the ancestor is 1, so the answer is 0 + 1 - 0 = 1. Both match the sample.

## Code

**Input and output.** The reader loads the whole stream once and flushes answers in blocks.

```nim
const flushBlockBytes = 1 shl 17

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

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The scanner reads every operation before any work starts.
The output buffer keeps the write path flat.

**Offline operations and key compression.** Insert keys are sorted once, so every operation uses a small array index.

```nim
let operationCount = nextInt(inputData, scanPos)
var operationCode = newSeq[int](operationCount)
var firstArgument = newSeq[int](operationCount)
var secondArgument = newSeq[int](operationCount)
var insertedKeys = newSeq[int](operationCount)
var insertedCount = 0

for operationIndex in 0 .. operationCount - 1:
  let code = nextInt(inputData, scanPos)
  operationCode[operationIndex] = code
  if code == 0:
    let insertedKey = nextInt(inputData, scanPos)
    let insertedWeight = nextInt(inputData, scanPos)
    firstArgument[operationIndex] = insertedKey
    secondArgument[operationIndex] = insertedWeight
    insertedKeys[insertedCount] = insertedKey
    insertedCount += 1
  elif code == 1:
    firstArgument[operationIndex] = nextInt(inputData, scanPos)
  else:
    firstArgument[operationIndex] = nextInt(inputData, scanPos)
    secondArgument[operationIndex] = nextInt(inputData, scanPos)

insertedKeys.setLen(insertedCount)
insertedKeys.sort(proc(firstKey, secondKey: int): int = cmp(firstKey, secondKey))
var uniqueCount = 0
for keyIndex in 0 .. insertedCount - 1:
  if uniqueCount == 0 or insertedKeys[uniqueCount - 1] != insertedKeys[keyIndex]:
    insertedKeys[uniqueCount] = insertedKeys[keyIndex]
    uniqueCount += 1
insertedKeys.setLen(uniqueCount)

proc keyPosition(targetKey: int): int =
  var lowIndex = 0
  var highIndex = uniqueCount - 1
  while lowIndex <= highIndex:
    let middleIndex = (lowIndex + highIndex) div 2
    if insertedKeys[middleIndex] == targetKey:
      return middleIndex
    elif insertedKeys[middleIndex] < targetKey:
      lowIndex = middleIndex + 1
    else:
      highIndex = middleIndex - 1
  return -1
```

Deletes and queries reuse the same compressed positions.
`keyPosition` is a plain binary search over the sorted insert keys.

**Record tree.** Each node stores its maximum weight and the number of prefix and suffix records.

```nim
var segmentSize = 1
while segmentSize < uniqueCount:
  segmentSize = segmentSize * 2

let treeSize = 2 * segmentSize
var maxWeight = newSeq[int](treeSize)
var bestPosition = newSeq[int](treeSize)
var prefixRecordCount = newSeq[int](treeSize)
var suffixRecordCount = newSeq[int](treeSize)
var pointWeight = newSeq[int](uniqueCount)

for treeIndex in 0 .. treeSize - 1:
  bestPosition[treeIndex] = -1

proc calcPrefix(nodeIndex, threshold: int): int =
  if maxWeight[nodeIndex] <= threshold:
    return 0
  var current = nodeIndex
  var recordCount = 0
  while current < segmentSize:
    let leftNode = current * 2
    if maxWeight[leftNode] <= threshold:
      current = leftNode + 1
    else:
      recordCount += prefixRecordCount[current] - prefixRecordCount[leftNode]
      current = leftNode
  return recordCount + 1

proc calcSuffix(nodeIndex, threshold: int): int =
  if maxWeight[nodeIndex] <= threshold:
    return 0
  var current = nodeIndex
  var recordCount = 0
  while current < segmentSize:
    let rightNode = current * 2 + 1
    if maxWeight[rightNode] <= threshold:
      current = rightNode - 1
    else:
      recordCount += suffixRecordCount[current] - suffixRecordCount[rightNode]
      current = rightNode
  return recordCount + 1

proc pullNode(nodeIndex: int) =
  let leftNode = nodeIndex * 2
  let rightNode = leftNode + 1
  if maxWeight[leftNode] >= maxWeight[rightNode]:
    maxWeight[nodeIndex] = maxWeight[leftNode]
    bestPosition[nodeIndex] = bestPosition[leftNode]
  else:
    maxWeight[nodeIndex] = maxWeight[rightNode]
    bestPosition[nodeIndex] = bestPosition[rightNode]
  prefixRecordCount[nodeIndex] = prefixRecordCount[leftNode] +
    calcPrefix(rightNode, maxWeight[leftNode])
  suffixRecordCount[nodeIndex] = suffixRecordCount[rightNode] +
    calcSuffix(leftNode, maxWeight[rightNode])

proc updateNode(position, value: int) =
  var current = segmentSize + position
  maxWeight[current] = value
  if value > 0:
    bestPosition[current] = position
    prefixRecordCount[current] = 1
    suffixRecordCount[current] = 1
  else:
    bestPosition[current] = -1
    prefixRecordCount[current] = 0
    suffixRecordCount[current] = 0
  current = current div 2
  while current >= 1:
    pullNode(current)
    current = current div 2
```

`calcPrefix` and `calcSuffix` descend one path and add stored counts.
`pullNode` rebuilds a node from its two children in O(log N).

**Range maximum and depth.** The range maximum finds the ancestor; two sibling walks count the visible records.

```nim
proc rangeBestPosition(queryLeft, queryRight: int): int =
  var leftIndex = queryLeft + segmentSize
  var rightIndex = queryRight + segmentSize
  var leftBest = -1
  var rightBest = -1
  while leftIndex <= rightIndex:
    if (leftIndex and 1) == 1:
      let candidate = bestPosition[leftIndex]
      if candidate >= 0 and (leftBest < 0 or pointWeight[candidate] > pointWeight[leftBest]):
        leftBest = candidate
      leftIndex += 1
    if (rightIndex and 1) == 0:
      let candidate = bestPosition[rightIndex]
      if candidate >= 0 and (rightBest < 0 or pointWeight[candidate] > pointWeight[rightBest]):
        rightBest = candidate
      rightIndex -= 1
    leftIndex = leftIndex div 2
    rightIndex = rightIndex div 2
  if leftBest < 0:
    return rightBest
  if rightBest < 0:
    return leftBest
  if pointWeight[leftBest] >= pointWeight[rightBest]:
    return leftBest
  return rightBest

proc nodeDepth(position: int): int =
  let ownWeight = pointWeight[position]
  var threshold = ownWeight
  var leftRecords = 0
  var current = segmentSize + position
  while current > 1:
    if (current and 1) == 1:
      let sibling = current - 1
      leftRecords += calcSuffix(sibling, threshold)
      if maxWeight[sibling] > threshold:
        threshold = maxWeight[sibling]
    current = current div 2
  threshold = ownWeight
  var rightRecords = 0
  current = segmentSize + position
  while current > 1:
    if (current and 1) == 0:
      let sibling = current + 1
      rightRecords += calcPrefix(sibling, threshold)
      if maxWeight[sibling] > threshold:
        threshold = maxWeight[sibling]
    current = current div 2
  return leftRecords + rightRecords
```

The left walk visits the left siblings from nearest to farthest.
The right walk does the mirror image.

**Operation loop.** Inserts and deletes update one leaf; queries combine depths.

```nim
for operationIndex in 0 .. operationCount - 1:
  let code = operationCode[operationIndex]
  if code == 0:
    let position = keyPosition(firstArgument[operationIndex])
    pointWeight[position] = secondArgument[operationIndex]
    updateNode(position, secondArgument[operationIndex])
  elif code == 1:
    let position = keyPosition(firstArgument[operationIndex])
    pointWeight[position] = 0
    updateNode(position, 0)
  else:
    let firstPosition = keyPosition(firstArgument[operationIndex])
    let secondPosition = keyPosition(secondArgument[operationIndex])
    var lowPosition = firstPosition
    var highPosition = secondPosition
    if lowPosition > highPosition:
      let savedPosition = lowPosition
      lowPosition = highPosition
      highPosition = savedPosition
    let ancestorPosition = rangeBestPosition(lowPosition, highPosition)
    let answer = nodeDepth(firstPosition) + nodeDepth(secondPosition) -
                 2 * nodeDepth(ancestorPosition)
    appendOutput($answer)
    outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

Each query prints one integer.
The final flush empties the output buffer.

## Complexity

Each insert, delete and query walks a logarithmic number of segment tree nodes, and each record count is another logarithmic descent.

| phase | time | space |
|---|---|---|
| input read and compression | O(N log N) | O(N) |
| insert or delete | O(log² N) | O(N) |
| range maximum | O(log N) | O(N) |
| depth of one node | O(log² N) | O(N) |
| distance query | O(log² N) | O(N) |

| measure | Big O |
|---|---|
| time per operation | O(log² N) |
| total time | O(N log² N) |
| space | O(N) |

A parent-pointer walk is faster on a balanced treap but degrades to O(N) per query on a legal chain. The record tree keeps the worst case at O(log² N).
