# SBW — Super Borboletas World (SPOJ)

<https://www.spoj.com/problems/SBW/>

## Problem

The game keeps many indexed lists. Operations append a value, clear a range of lists, or ask for the largest XOR of consecutive values across a range of lists. Each query prints one integer.

Input holds several test cases. A case starts with Q, followed by Q operations. Operation `2 x y` appends y to list x. Operation `1 x y` clears lists x through y. Operation `0 x y` queries lists x through y. A line holding a single zero ends the input. Both x and y stay below 10^14.

| item | bound |
|---|---|
| operations per case Q | 1 to 100000 |
| list index and value | 0 to 100000000000000 |
| multiple test cases | until a single zero |
| judge limit | 1000 ms, 1536 MB |

Sample input:

```
14
2 2 1
2 2 2
2 2 1
2 2 1
2 2 2
2 3 1
2 3 2
2 3 7
0 1 2
0 2 3
1 3 3
0 1 3
1 1 3
0 1 3
0
```

Sample output:

```
3
7
3
0
```

## Idea

Two prefixes of a list mark the ends of a consecutive block. Their XOR is that block's XOR. Think of two landmarks naming a stretch of road. The maximum subarray XOR is therefore the largest XOR of any two prefixes.

A binary trie of prefix XOR values answers that largest-pair question in one root-to-leaf walk. Offline compression turns arbitrary list indices into array slots, and a segment tree over those slots answers a range of lists in logarithmic time. A clear is recorded as a lazy tag on the tree instead of visiting every list, so clearing a million lists costs the same as clearing one. The tag carries the operation number, and an append meets it at the leaf and starts a fresh trie only when that tag is newer than the list's last reset.

Visiting every list on every clear would cost O(Q²). The lazy tag plus one trie walk per append keeps the whole run near O(Q log Q).

## Why It Works

1. A consecutive block from index i to j has XOR equal to prefix[j] XOR prefix[i].
2. A binary trie walks bits from high to low and prefers the opposite bit at each step.
3. Inserting a new prefix gives its best partner among all earlier prefixes in one walk.
4. The segment tree stores the best value of each list at its leaf and the maximum at each internal node.
5. A range query returns the maximum over exactly the lists whose indices lie inside the range.
6. A clear tag on a tree node marks every list below it as empty without touching them.
7. The newest tag on the path to a leaf is the last clear that covered that list; a larger tag than the list's epoch resets its trie.

| term | meaning |
|---|---|
| `insertKeys` | sorted distinct list indices used by append operations |
| `segmentTag` | operation number of the newest clear covering a node |
| `listEpoch` | operation number of the last clear applied to one list |
| `listRoot` | trie root for one list, zero when the list is empty |
| `listBest` | largest subarray XOR of one list |
| `segmentMax` | maximum list value stored at each tree node |

Take the sample. List 2 holds 1, 2, 1, 1, 2. Its best consecutive XOR is 3. List 3 holds 1, 2, 7 and its best is 7. The first query returns 3, and the second returns 7. Clearing list 3 leaves only list 2, so the next query returns 3.

The trie stores 47 bits, which covers values below 10^14. Each appended value creates at most 47 nodes. A cleared list keeps its old nodes but starts a fresh trie when it is filled again.

## Code

**Trie insert and best partner.** Both walks touch one node per bit.

```nim
proc trieInsert(rootIndex: var int, value: int) =
  if rootIndex == 0:
    rootIndex = newNode()
  var node = rootIndex
  for bit in countdown(highestValueBit, 0):
    let oneBit = (value shr bit) and 1
    if oneBit == 0:
      if trieZero[node] == 0:
        let freshNode = newNode()
        trieZero[node] = freshNode
      node = trieZero[node]
    else:
      if trieOne[node] == 0:
        let freshNode = newNode()
        trieOne[node] = freshNode
      node = trieOne[node]

proc trieMaxXor(rootIndex: int, value: int): int =
  if rootIndex == 0:
    return 0
  var node = rootIndex
  var best = 0
  for bit in countdown(highestValueBit, 0):
    if node == 0:
      break
    let oneBit = (value shr bit) and 1
    let wanted = 1 - oneBit
    if wanted == 0 and trieZero[node] != 0:
      best = best or (1 shl bit)
      node = trieZero[node]
    elif wanted == 1 and trieOne[node] != 0:
      best = best or (1 shl bit)
      node = trieOne[node]
    elif oneBit == 0:
      node = trieZero[node]
    else:
      node = trieOne[node]
  return best

```

**Lazy clear machinery.** A tag marks a whole subtree as empty; a push forwards it to the children.

```nim
proc applyClear(node, tag: int) =
  segmentMax[node] = 0
  if tag > segmentTag[node]:
    segmentTag[node] = tag

proc pushTag(node: int) =
  let tag = segmentTag[node]
  if tag != 0:
    applyClear(node * 2, tag)
    applyClear(node * 2 + 1, tag)
    segmentTag[node] = 0

proc pullMax(node: int) =
  var largest = segmentMax[node * 2]
  if segmentMax[node * 2 + 1] > largest:
    largest = segmentMax[node * 2 + 1]
  segmentMax[node] = largest

proc clearRange(node, leftEdge, rightEdge, queryLeft, queryRight, tag: int) =
  if queryLeft <= leftEdge and rightEdge <= queryRight:
    applyClear(node, tag)
    return
  pushTag(node)
  let middle = (leftEdge + rightEdge) div 2
  if queryLeft <= middle:
    clearRange(node * 2, leftEdge, middle, queryLeft, queryRight, tag)
  if queryRight > middle:
    clearRange(node * 2 + 1, middle + 1, rightEdge, queryLeft, queryRight, tag)
  pullMax(node)

```

**Append at a leaf.** The leaf tag decides whether the list starts over before the new prefix is inserted.

```nim
proc appendValue(node, leftEdge, rightEdge, position, value: int) =
  if leftEdge == rightEdge:
    let clearTag = segmentTag[node]
    if clearTag > listEpoch[position]:
      listEpoch[position] = clearTag
      listRoot[position] = 0
      listPrefix[position] = 0
      listBest[position] = 0
    if listRoot[position] == 0:
      listRoot[position] = newNode()
      trieInsert(listRoot[position], 0)
    let newPrefix = listPrefix[position] xor value
    let candidate = trieMaxXor(listRoot[position], newPrefix)
    if int64(candidate) > listBest[position]:
      listBest[position] = int64(candidate)
    trieInsert(listRoot[position], newPrefix)
    listPrefix[position] = newPrefix
    segmentMax[node] = listBest[position]
    return
  pushTag(node)
  let middle = (leftEdge + rightEdge) div 2
  if position <= middle:
    appendValue(node * 2, leftEdge, middle, position, value)
  else:
    appendValue(node * 2 + 1, middle + 1, rightEdge, position, value)
  pullMax(node)

```

**Range query and tree setup.** The query pushes tags on its way down so every child value is current.

```nim
proc queryRange(node, leftEdge, rightEdge, queryLeft, queryRight: int): int64 =
  if queryLeft <= leftEdge and rightEdge <= queryRight:
    return segmentMax[node]
  pushTag(node)
  let middle = (leftEdge + rightEdge) div 2
  var best: int64 = 0
  if queryLeft <= middle:
    best = queryRange(node * 2, leftEdge, middle, queryLeft, queryRight)
  if queryRight > middle:
    let otherValue = queryRange(node * 2 + 1, middle + 1, rightEdge, queryLeft, queryRight)
    if otherValue > best:
      best = otherValue
  return best

proc segmentInit(count: int) =
  segmentSize = 1
  while segmentSize < count:
    segmentSize = segmentSize * 2
  segmentMax = newSeq[int64](2 * segmentSize)
  segmentTag = newSeq[int](2 * segmentSize)
  listRoot = newSeq[int](count)
  listPrefix = newSeq[int](count)
  listBest = newSeq[int64](count)
  listEpoch = newSeq[int](count)

```

**Main loop.** Each operation maps its index range to compressed slots and calls one tree routine.

```nim
for caseIndex in 0 .. caseStarts.len - 1:
  let caseBegin = caseStarts[caseIndex]
  var caseFinish = opKind.len
  if caseIndex + 1 < caseStarts.len:
    caseFinish = caseStarts[caseIndex + 1]
  segmentInit(keyCount)
  trieZero.setLen(1)
  trieOne.setLen(1)
  for operationIndex in caseBegin .. caseFinish - 1:
    let kind = opKind[operationIndex]
    let firstValue = opFirst[operationIndex]
    let secondValue = opSecond[operationIndex]
    let tag = operationIndex - caseBegin + 1
    if kind == 2:
      let listIndex = findExact(firstValue)
      if listIndex >= 0:
        appendValue(1, 0, segmentSize - 1, listIndex, secondValue)
    elif kind == 1:
      let leftIndex = lowerBound(firstValue)
      let rightIndex = upperBound(secondValue) - 1
      if leftIndex <= rightIndex:
        clearRange(1, 0, segmentSize - 1, leftIndex, rightIndex, tag)
    else:
      let leftIndex = lowerBound(firstValue)
      let rightIndex = upperBound(secondValue) - 1
      var answer: int64 = 0
      if leftIndex <= rightIndex:
        answer = queryRange(1, 0, segmentSize - 1, leftIndex, rightIndex)
      appendOutput($answer)
      outputBuffer.add '\n'

```

## Complexity

Each append is one trie walk plus one tree descent; each clear is one lazy tree update.

| phase | time | space |
|---|---|---|
| compression sort | O(K log K) | O(K) |
| append | O(47 + log K) | O(47) new trie nodes |
| clear | O(log K) | O(1) extra |
| query | O(log K) | O(1) extra |

| measure | Big O |
|---|---|
| time | O(Q (47 + log K)) |
| space | O(Q · 47) |

Visiting every list on every clear would cost O(Q²); the lazy tag removes that factor.
