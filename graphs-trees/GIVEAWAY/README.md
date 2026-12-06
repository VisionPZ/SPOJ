# GIVEAWAY — Give Away (SPOJ)
<https://www.spoj.com/problems/GIVEAWAY/>

## Problem

Keep an array of N integers under point updates. A count query asks how many entries in an index interval are at least a threshold. Print one answer line for each count query; update queries print nothing.

The first line holds N. The next line holds N values. The next line holds Q, followed by Q queries. A type 0 query has the form `0 a b c` with `1 <= a <= b <= N`. A type 1 query has the form `1 a b` and sets entry a to b.

| item | bound |
|---|---|
| array size N | 1 to 500000 |
| query count Q | 1 to 100000 |
| array value | 1 to 1000000000 |
| query threshold | 1 to 1000000000 |
| judge limit | 1000 ms to 2000 ms, 1536 MB |

Updates and count queries share one array, so a static answer table does not work.

Sample input:

```
5
1 2 3 4 5
3
0 1 5 10
1 2 20
0 1 3 10
```

The sample has two count queries around one update.

Sample output:

```
0
1
```

The first count is zero and the second is one.

## Idea

Think of the array as a stadium of nested sections. Each section keeps a sorted card index of its own entries plus a tally strip. A count query reads two sections per level and never touches the entries one by one.

The real mechanism is a segment tree over indices. Each node stores its values in sorted order, and a Fenwick tree over the sorted slots records which slots hold an entry. `lowerBoundNode` finds the first slot at or above the threshold. `fenwickPrefix` counts the entries below that slot, and one subtraction gives the node's answer. Any interval splits into at most two nodes per level.

A point update changes one leaf. Every ancestor needs its tally moved from the old value's slot to the new value's slot. `slotToParent` supplies those slots without a search, so an update costs one Fenwick step per level.

A plain interval scan costs O(N) per query. That is 500000 reads at the largest bounds, which no time limit here survives.

## Why It Works

1. Node sizes double on the way up, so an interval covers at most two nodes per level.
2. Each node's list holds every value its positions can ever take: the starting value plus every later update.
3. A value keeps its slot for the whole run, so the tally strip never shifts an entry.
4. `lowerBoundNode` returns the first slot whose value is at least the threshold.
5. The Fenwick prefix at that slot counts the entries below the threshold.
6. A node's answer is its range length minus that prefix.
7. An update moves one tally in each node from the leaf to the root.
8. A position updated more than `heavyUpdateCount` times leaves the tree, and each query corrects that single position by hand.

| term | meaning |
|---|---|
| `nodeValues` | one flat array holding every node's sorted values |
| `nodeCounts` | one flat array holding every node's Fenwick tally |
| `nodeRangeLength` | number of array positions a node covers |
| `slotToParent` | slot of the same entry in the parent node |
| `lowerBoundNode` | first slot at or above a threshold |
| `fenwickPrefix` | number of entries below a slot |
| `nodeContribution` | answer of one node for one threshold |

The two views separate value order from index order.

The generator script produced this tree from the sample, with the single update folded into every list.

| node | positions | sorted values |
|---|---|---|
| 1 | 5 | 1 2 3 4 5 20 |
| 2 | 3 | 1 4 5 |
| 3 | 2 | 2 3 20 |
| 4 | 2 | 4 5 |
| 5 | 1 | 1 |
| 6 | 1 | 2 20 |
| 7 | 1 | 3 |
| 8 | 1 | 4 |
| 9 | 1 | 5 |

Node 3 already holds the value 20, so the update only moves a tally.

| step | nodes used | cut slots | answer |
|---|---|---|---|
| `0 1 5 10` | 5, 3, 4 | 1, 2, 2 | (1 - 1) + (2 - 2) + (2 - 2) = 0 |
| `1 2 20` | 6, 3, 1 | 0 to 1, 0 to 2, 1 to 5 | - |
| `0 1 3 10` | 5, 3 | 1, 2 | (1 - 1) + (2 - 1) = 1 |

The update moves one tally per level, and the last query reads the new tally.

## Code

**Constants, input and output.** One bulk read, one hand scanner, one flushed buffer.

```nim
const flushBlockBytes = 1 shl 17
const heavyUpdateCount = 3000

proc readStreamBytes(): string =
  var resultText = ""
  var chunk = newString(1 shl 16)
  while true:
    let got = readBuffer(stdin, addr chunk[0], chunk.len)
    if got <= 0:
      break
    let oldLength = resultText.len
    resultText.setLen(oldLength + got)
    copyMem(addr resultText[oldLength], addr chunk[0], got)
  return resultText

var inputData = readStreamBytes()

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

`nextInt` reads every number from the one input string.
`appendOutput` flushes in 128 KiB blocks.

**Possible values.** Each position lists its starting value and every later value, sorted once.

```nim
var possibleStart = newSeq[int](elementCount)
var possibleTotal = 0
for elementIndex in 0 .. elementCount - 1:
  possibleStart[elementIndex] = possibleTotal
  if heavySlot[elementIndex] >= 0:
    possibleTotal += 1
  else:
    possibleTotal += 1 + int(updateCountPerPosition[elementIndex])
var possibleValues = newSeq[int32](possibleTotal)
var nextFreeSlot = newSeq[int](elementCount)
for elementIndex in 0 .. elementCount - 1:
  possibleValues[possibleStart[elementIndex]] = initialValues[elementIndex]
  nextFreeSlot[elementIndex] = possibleStart[elementIndex] + 1
for queryIndex in 0 .. queryCount - 1:
  if queryType[queryIndex] == 1:
    let position = int(queryFirst[queryIndex]) - 1
    if heavySlot[position] < 0:
      possibleValues[nextFreeSlot[position]] = querySecond[queryIndex]
      nextFreeSlot[position] += 1
```

`possibleStart` gives each position its slice of the flat array.
`nextFreeSlot` fills the slices in input order.
A heavy position keeps one slot only.

**Node sizes and slots.** Every node learns its list length and its range length before any value moves.

```nim
let nodeCount = 2 * elementCount
var nodeStart = newSeq[int32](nodeCount)
var nodeListLength = newSeq[int32](nodeCount)
var nodeRangeLength = newSeq[int32](nodeCount)
for elementIndex in 0 .. elementCount - 1:
  let leafNode = elementCount + elementIndex
  if heavySlot[elementIndex] >= 0:
    nodeListLength[leafNode] = 1
  else:
    nodeListLength[leafNode] = int32(1 + int(updateCountPerPosition[elementIndex]))
  nodeRangeLength[leafNode] = 1
var nodeIndex = elementCount - 1
while nodeIndex >= 1:
  nodeListLength[nodeIndex] = nodeListLength[2 * nodeIndex] + nodeListLength[2 * nodeIndex + 1]
  nodeRangeLength[nodeIndex] = nodeRangeLength[2 * nodeIndex] + nodeRangeLength[2 * nodeIndex + 1]
  nodeIndex -= 1
var slotTotal = 0
nodeIndex = 0
while nodeIndex < nodeCount:
  nodeStart[nodeIndex] = int32(slotTotal)
  slotTotal += int(nodeListLength[nodeIndex])
  nodeIndex += 1
```

Leaves sit at `elementCount + elementIndex`.
Each parent sums its two children.
`nodeStart` turns the totals into offsets in one flat array.

**Leaf fill and merge.** Leaves copy their position's list, and each parent merges its children while recording `slotToParent`.

```nim
for elementIndex in 0 .. elementCount - 1:
  let leafNode = elementCount + elementIndex
  let base = int(nodeStart[leafNode])
  let length = int(nodeListLength[leafNode])
  let sourceStart = possibleStart[elementIndex]
  var offset = 0
  while offset < length:
    nodeValues[base + offset] = possibleValues[sourceStart + offset]
    nodeCounts[base + offset] = 0
    offset += 1
  let initialValue = initialValues[elementIndex]
  var initialSlot = 0
  while nodeValues[base + initialSlot] != initialValue:
    initialSlot += 1
  nodeCounts[base + initialSlot] = 1

proc mergeNode(nodeIndex: int) =
  let leftNode = 2 * nodeIndex
  let rightNode = leftNode + 1
  var leftPos = int(nodeStart[leftNode])
  var rightPos = int(nodeStart[rightNode])
  let leftEnd = leftPos + int(nodeListLength[leftNode])
  let rightEnd = rightPos + int(nodeListLength[rightNode])
  let outBase = int(nodeStart[nodeIndex])
  var outPos = outBase
  while leftPos < leftEnd and rightPos < rightEnd:
    if nodeValues[leftPos] <= nodeValues[rightPos]:
      nodeValues[outPos] = nodeValues[leftPos]
      nodeCounts[outPos] = nodeCounts[leftPos]
      slotToParent[leftPos] = int32(outPos - outBase)
      leftPos += 1
    else:
      nodeValues[outPos] = nodeValues[rightPos]
      nodeCounts[outPos] = nodeCounts[rightPos]
      slotToParent[rightPos] = int32(outPos - outBase)
      rightPos += 1
    outPos += 1
  while leftPos < leftEnd:
    nodeValues[outPos] = nodeValues[leftPos]
    nodeCounts[outPos] = nodeCounts[leftPos]
    slotToParent[leftPos] = int32(outPos - outBase)
    leftPos += 1
    outPos += 1
  while rightPos < rightEnd:
    nodeValues[outPos] = nodeValues[rightPos]
    nodeCounts[outPos] = nodeCounts[rightPos]
    slotToParent[rightPos] = int32(outPos - outBase)
    rightPos += 1
    outPos += 1
```

A leaf starts with one tally at its starting value.
`mergeNode` copies values and tallies in sorted order.
Each copied slot records its new index in the parent.

**Fenwick build and one node's answer.** The tallies become a Fenwick tree, then one lookup answers a whole node.

```nim
nodeIndex = 1
while nodeIndex < nodeCount:
  let base = int(nodeStart[nodeIndex])
  let length = int(nodeListLength[nodeIndex])
  var offset = 1
  while offset <= length:
    let parentOffset = offset + (offset and -offset)
    if parentOffset <= length:
      nodeCounts[base + parentOffset - 1] += nodeCounts[base + offset - 1]
    offset += 1
  nodeIndex += 1

proc lowerBoundNode(nodeIndex: int, target: int32): int =
  let base = int(nodeStart[nodeIndex])
  var lowIndex = 0
  var highIndex = int(nodeListLength[nodeIndex])
  while lowIndex < highIndex:
    let middleIndex = (lowIndex + highIndex) shr 1
    if nodeValues[base + middleIndex] < target:
      lowIndex = middleIndex + 1
    else:
      highIndex = middleIndex
  return lowIndex

proc fenwickPrefix(nodeIndex: int, count: int): int =
  let base = int(nodeStart[nodeIndex])
  var index = count
  var total = 0
  while index > 0:
    total += int(nodeCounts[base + index - 1])
    index -= index and -index
  return total

proc nodeContribution(nodeIndex: int, threshold: int32): int =
  let cut = lowerBoundNode(nodeIndex, threshold)
  let full = int(nodeRangeLength[nodeIndex])
  if cut == 0:
    return full
  if cut == int(nodeListLength[nodeIndex]):
    return 0
  return full - fenwickPrefix(nodeIndex, cut)
```

The build pass adds each tally into the slots above it.
`lowerBoundNode` is a plain binary search over the node's slice.
`nodeContribution` subtracts the entries below the cut from the node's range length.

**One count query.** The interval becomes nodes, and each node contributes its own answer.

```nim
proc countAtLeast(leftPosition: int, rightPosition: int, threshold: int32): int =
  var leftNode = leftPosition + elementCount
  var rightNode = rightPosition + elementCount + 1
  var answer = 0
  while leftNode < rightNode:
    if (leftNode and 1) == 1:
      answer += nodeContribution(leftNode, threshold)
      leftNode += 1
    if (rightNode and 1) == 1:
      rightNode -= 1
      answer += nodeContribution(rightNode, threshold)
    leftNode = leftNode shr 1
    rightNode = rightNode shr 1
  return answer
```

`rightNode` is one past the interval's end.
The two boundary tests pick the nodes that cover the interval exactly.
Each level moves both pointers up by one step.

**One update.** The new tally appears at the leaf and climbs to the root.

```nim
proc assignValue(position: int, newValue: int32) =
  let oldValue = currentValues[position]
  if oldValue == newValue:
    return
  currentValues[position] = newValue
  var nodeIndex = position + elementCount
  var oldSlot = lowerBoundNode(nodeIndex, oldValue)
  var newSlot = lowerBoundNode(nodeIndex, newValue)
  while true:
    let base = int(nodeStart[nodeIndex])
    let length = int(nodeListLength[nodeIndex])
    var removeIndex = oldSlot + 1
    while removeIndex <= length:
      nodeCounts[base + removeIndex - 1] -= 1
      removeIndex += removeIndex and -removeIndex
    var insertIndex = newSlot + 1
    while insertIndex <= length:
      nodeCounts[base + insertIndex - 1] += 1
      insertIndex += insertIndex and -insertIndex
    if nodeIndex == 1:
      break
    oldSlot = int(slotToParent[base + oldSlot])
    newSlot = int(slotToParent[base + newSlot])
    nodeIndex = nodeIndex shr 1
```

The leaf finds both slots with a binary search.
Every level decrements the old slot and increments the new one.
`slotToParent` moves both slots up without another search.

**Main loop.** Count queries read the tree, and updates go through `assignValue` or the heavy path.

```nim
for queryIndex in 0 .. queryCount - 1:
  if queryType[queryIndex] == 0:
    let leftPosition = int(queryFirst[queryIndex]) - 1
    let rightPosition = int(querySecond[queryIndex]) - 1
    let threshold = queryThird[queryIndex]
    var answer = countAtLeast(leftPosition, rightPosition, threshold)
    if heavyPositions.len > 0:
      for heavyEntry in 0 .. heavyPositions.len - 1:
        let position = int(heavyPositions[heavyEntry])
        if position >= leftPosition and position <= rightPosition:
          if currentValues[position] >= threshold:
            answer += 1
          if initialValues[position] >= threshold:
            answer -= 1
    appendOutput($answer)
    outputBuffer.add '\n'
  else:
    let position = int(queryFirst[queryIndex]) - 1
    if heavySlot[position] >= 0:
      currentValues[position] = querySecond[queryIndex]
    else:
      assignValue(position, querySecond[queryIndex])
```

Each heavy position inside the interval replaces its starting tally with its current one.
The last two lines flush the buffered answers once.

## Complexity

Each count query reads at most two nodes per level, and each update touches one node per level.

| phase | time | space |
|---|---|---|
| input read | one pass over the whole stream | one input string |
| possible values | one sort per position | one flat list |
| tree build | one merge per node | values, tallies, slots |
| count query | binary search plus Fenwick prefix per node | constant |
| point update | one Fenwick step per node per value | constant |

The build runs once, and the query loop repeats only the last two rows.

| measure | Big O |
|---|---|
| build | O((N + U) log N) |
| count query | O(log^2 N) |
| point update | O(log^2 N) |
| space | O((N + U) log N) |

Here U is the number of type 1 queries, and every list stays inside the array bounds.

A plain interval scan would cost O(N) per count query, which is O(QN) overall.

The tree turns every count query into a few hundred slot reads instead.
