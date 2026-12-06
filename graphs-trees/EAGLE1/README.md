# EAGLE1 — Eagle and Dogs (SPOJ)

<https://www.spoj.com/problems/EAGLE1/>

## Problem

Eagle walks along unused roads of a weighted tree until no unused road remains at his current intersection. For each starting intersection, report the largest number of dogs he can see on such a walk.

The first line gives the test count T. Each test case gives n, then n - 1 triples u, v, d. Print n space-separated values per case.

| item | bound |
|---|---|
| test count T | 1 to 10 |
| intersections n | 2 to 100000 |
| dogs per road d | 1 to 10^9 |
| judge limit | 1000 ms, 1536 MB |

An unused road cannot be retraced, so a walk follows a simple path away from its start.

Sample input:

```
1
4
1 2 3
3 2 4
3 4 5
```

Sample output:

```
12 9 7 12
```

## Idea

A walk that never reuses a road follows one simple path, like walking away from a camp along one branch and never doubling back. The worst path from a node ends at a farthest node, and in a tree every farthest node is an endpoint of the diameter.

The algorithm finds the two diameter endpoints with three iterative tree walks. Distances from both endpoints give the answer for all nodes at once. A naïve search from each node would run a full traversal n times.

Each traversal is linear in n, and no recursion is used, so deep chains stay safe. The input is read in one block, and the answers are written through one large output block.

## Why It Works

1. After crossing an edge, Eagle cannot cross it again, so the walk never returns to a visited node.
2. Any simple path from a start can be realized by choosing its edges in order.
3. The worst score from a start is therefore its maximum weighted distance to another node.
4. In a tree, a farthest node from any start is one of the two diameter endpoints.
5. Taking the larger of the two endpoint distances gives that maximum.

| term | meaning |
|---|---|
| `farthestWalk` | iterative traversal returning the farthest node and filling distances |
| `fromFirstEnd` | distances from the first diameter endpoint |
| `fromSecondEnd` | distances from the second diameter endpoint |
| `edgeWeight` | dogs seen on one directed edge slot |
| `head` | first edge slot stored for each intersection |

Distances use int64 because a chain can exceed 10^13 dogs. Edge slots and node numbers fit in int32, which keeps the adjacency arrays small.

A script-generated trace for the sample tree:

```
diameter ends 1 and 4
dist from 1: 0 3 7 12
dist from 4: 12 9 5 0
answer:      12 9 7 12
```

The last row matches the sample output.

## Code

**Buffers and the integer writer.** One 2 MiB block holds the output, and each number is written digit by digit into it.

```nim
const inputBlockBytes = 1 shl 20
const outputBlockBytes = 1 shl 21
const digitMark = 48

var outputBuffer = newString(outputBlockBytes)
var outputBytes = cast[ptr UncheckedArray[char]](addr outputBuffer[0])
var outputPos = 0

proc flushOutput() =
  if outputPos > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputPos)
    outputPos = 0

proc appendChar(value: char) =
  if outputPos + 24 > outputBuffer.len:
    flushOutput()
  outputBytes[outputPos] = value
  outputPos += 1

const digitPair = block:
  var table: array[100, array[2, char]]
  for pairValue in 0 .. 99:
    table[pairValue][0] = char(pairValue div 10 + digitMark)
    table[pairValue][1] = char(pairValue mod 10 + digitMark)
  table

proc appendInt(value: int64) =
  if outputPos + 24 > outputBuffer.len:
    flushOutput()
  var digitBuffer: array[24, char]
  var digitCount = 0
  if value == 0:
    digitBuffer[0] = '0'
    digitCount = 1
  else:
    var remaining = uint64(value)
    while remaining >= 100'u64:
      let pairValue = int(remaining mod 100'u64)
      remaining = remaining div 100'u64
      digitBuffer[digitCount] = digitPair[pairValue][1]
      digitBuffer[digitCount + 1] = digitPair[pairValue][0]
      digitCount += 2
    let tailValue = int(remaining)
    if tailValue >= 10:
      digitBuffer[digitCount] = digitPair[tailValue][1]
      digitBuffer[digitCount + 1] = digitPair[tailValue][0]
      digitCount += 2
    else:
      digitBuffer[digitCount] = char(tailValue + digitMark)
      digitCount += 1
  var digitIndex = digitCount - 1
  while digitIndex >= 0:
    outputBytes[outputPos] = digitBuffer[digitIndex]
    outputPos += 1
    digitIndex -= 1
```

The room check keeps 24 free bytes, enough for any 64-bit value plus a separator.
Two digits are produced per division, and the digits are collected backwards into a small stack array, so no string is allocated per number.

**Raw byte scanner.** The stream size is read first, so the buffer is allocated once, then parsed by one pointer walk that allocates nothing.

```nim
proc nextInt(bytes: ptr UncheckedArray[char], length: int, pos: var int): int {.inline.} =
  while pos < length and (bytes[pos] < '0' or bytes[pos] > '9'):
    pos += 1
  var value = 0
  while pos < length and bytes[pos] >= '0' and bytes[pos] <= '9':
    value = value * 10 + int(bytes[pos]) - digitMark
    pos += 1
  return value
```

Skipping non-digits handles spaces, newlines and carriage returns in one path.

**One traversal.** The walk marks unvisited nodes with -1, pushes neighbors on an explicit stack, and returns the farthest node it reached.

```nim
proc farthestWalk(nodeCount: int, head: seq[int32], neighborNode: seq[int32], nextEdge: seq[int32], edgeWeight: seq[int64], startNode: int, distances: var seq[int64]): int =
  for nodeIndex in 0 .. nodeCount:
    distances[nodeIndex] = -1
  var walkStack = newSeq[int32](nodeCount + 1)
  var stackTop = 0
  walkStack[0] = int32(startNode)
  distances[startNode] = 0
  var farthestNode = startNode
  while stackTop >= 0:
    let currentNode = int(walkStack[stackTop])
    stackTop -= 1
    if distances[currentNode] > distances[farthestNode]:
      farthestNode = currentNode
    var edgeIndex = head[currentNode]
    while edgeIndex != -1:
      let neighbor = int(neighborNode[edgeIndex])
      if distances[neighbor] < 0:
        distances[neighbor] = distances[currentNode] + edgeWeight[edgeIndex]
        stackTop += 1
        walkStack[stackTop] = int32(neighbor)
      edgeIndex = nextEdge[edgeIndex]
  return farthestNode
```

Every edge slot is inspected once per walk, and the stack never holds more than n nodes.

**Driver.** Read the stream, build forward and reverse edge slots, run three walks, and emit one line.

```nim
proc run() =
  var inputData = newString(inputBlockBytes)
  let declaredSize = stdin.getFileSize()
  if declaredSize > int64(inputData.len):
    inputData.setLen(int(declaredSize) + 8)
  var totalBytes = 0
  while true:
    if totalBytes == inputData.len:
      inputData.setLen(inputData.len * 2)
    let bytesRead = stdin.readBuffer(addr inputData[totalBytes], inputData.len - totalBytes)
    if bytesRead <= 0:
      break
    totalBytes = totalBytes + bytesRead
  inputData.setLen(totalBytes)
  let inputBytes = cast[ptr UncheckedArray[char]](unsafeAddr inputData[0])
  let inputLength = inputData.len

  var scanPos = 0
  let caseCount = nextInt(inputBytes, inputLength, scanPos)
  for caseIndex in 0 .. caseCount - 1:
    let nodeCount = nextInt(inputBytes, inputLength, scanPos)
    var head = newSeq[int32](nodeCount + 1)
    for nodeIndex in 0 .. nodeCount:
      head[nodeIndex] = -1
    let edgeSlots = 2 * (nodeCount - 1)
    var neighborNode = newSeq[int32](edgeSlots)
    var nextEdge = newSeq[int32](edgeSlots)
    var edgeWeight = newSeq[int64](edgeSlots)
    var edgeIndex = 0
    for edgeNumber in 0 .. nodeCount - 2:
      let firstNode = nextInt(inputBytes, inputLength, scanPos)
      let secondNode = nextInt(inputBytes, inputLength, scanPos)
      let dogCount = int64(nextInt(inputBytes, inputLength, scanPos))
      neighborNode[edgeIndex] = int32(secondNode)
      edgeWeight[edgeIndex] = dogCount
      nextEdge[edgeIndex] = head[firstNode]
      head[firstNode] = int32(edgeIndex)
      edgeIndex += 1
      neighborNode[edgeIndex] = int32(firstNode)
      edgeWeight[edgeIndex] = dogCount
      nextEdge[edgeIndex] = head[secondNode]
      head[secondNode] = int32(edgeIndex)
      edgeIndex += 1
    var fromFirstEnd = newSeq[int64](nodeCount + 1)
    var fromSecondEnd = newSeq[int64](nodeCount + 1)
    let firstEnd = farthestWalk(nodeCount, head, neighborNode, nextEdge, edgeWeight, 1, fromFirstEnd)
    let secondEnd = farthestWalk(nodeCount, head, neighborNode, nextEdge, edgeWeight, firstEnd, fromFirstEnd)
    discard farthestWalk(nodeCount, head, neighborNode, nextEdge, edgeWeight, secondEnd, fromSecondEnd)
    for nodeIndex in 1 .. nodeCount:
      if nodeIndex > 1:
        appendChar(' ')
      if fromFirstEnd[nodeIndex] > fromSecondEnd[nodeIndex]:
        appendInt(fromFirstEnd[nodeIndex])
      else:
        appendInt(fromSecondEnd[nodeIndex])
    appendChar('\n')

  flushOutput()

run()
```

The first walk finds one end from node 1, the second finds the opposite end, and the third fills distances from that opposite end.
The second walk reuses `fromFirstEnd` because the old contents are only needed to locate the farthest node.
The input string doubles its capacity only when it is full, so the whole stream is read once.

## Complexity

Building the adjacency lists and walking the tree are both linear in n.

| phase | time | space |
|---|---|---|
| input read | one pass over input bytes | one input string |
| adjacency build | one visit per input edge | 2(n - 1) edge slots |
| three walks | three visits per node and edge | two distance arrays and one stack |
| output | one buffered line per case | one 2 MiB block |

The walks dominate the runtime for large n.

| measure | Big O |
|---|---|
| time | O(n) per test case |
| space | O(n) |

Trying each start separately would need n full traversals; this method uses three.
