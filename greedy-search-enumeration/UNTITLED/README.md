# UNTITLED — Untitled Problem (SPOJ)

<https://www.spoj.com/problems/UNTITLED/>

## Problem

Two sequences match when they have the same length and the same pairwise order. For each prefix of a text sequence, report the prefix length when some suffix matches one of the given patterns.

Input starts with the test count. Each test gives the number of sequences, then each sequence as a length followed by its integers. The first sequence is the text and the rest are patterns. Print matching prefix lengths in increasing order.

| item | bound |
|---|---|
| test cases | up to 3 |
| text length | up to 400000 |
| total pattern length | up to 100000 |
| integer value | up to 2^31 − 1 |
| repeated value inside a sequence | none |
| judge limit | 1000 ms, 1536 MB |

The total pattern length rules out comparing every suffix with every pattern.

Sample input:

```
2
2
1
1
1
2
3
3
3 1 2
2
4 5
2
10 1
```

Sample output:

```
1
2
3
```

## Idea

Rank each new value by how many earlier values in its sequence are smaller, like placing a card into a sorted hand. Two sequences match exactly when their rank lists match, so the original values stop mattering.

An Aho-Corasick trie stores pattern prefixes by these rank labels. A wavelet tree answers one question fast: in a range of a sequence, how many values are smaller than a given rank? A failure link moves to the longest shorter prefix with the same rank structure, and a terminal link reports a match ending at the current text position.

Each text position takes one trie step plus a bounded number of failure jumps. Comparing every suffix with every pattern costs O(n * total pattern length), which is far more.

Takeaway: turn order matching into rank matching, then answer every rank question with a wavelet tree.

## Why It Works

1. Two equal-length sequences match when their rank lists match, because ranks encode every pairwise comparison.
2. The rank label of a value inside a prefix is the count of earlier values that are smaller.
3. A wavelet tree answers "how many values in this range are below rank r" in O(log σ).
4. A failure link points to the longest proper suffix of a rank list that is also a trie prefix.
5. The terminal link of the current state names the matched pattern, if any, ending at this position.
6. Every text position advances one trie edge or follows a failure link, so the scan is linear in text length times the rank depth.

| term | meaning |
|---|---|
| `patternActualRanks` | compressed rank of every pattern value |
| `patternRanks` | rank-list labels stored on trie edges |
| `countLess` | count values below a rank inside a range |
| `buildWavelet` | build the range-count structure in one pass per bit |
| `findChild` | trie child with a given rank label |
| `trieTerminalLink` | nearest terminal node on a failure chain |
| `stateNode` | longest matched prefix after the current text value |

The table names the structures that carry rank queries and failure transitions.

A worked example comes from the second sample test:

```
text [3 1 2] has ranks [0 0 1]
pattern [4 5] has ranks [0 1], pattern [10 1] has ranks [0 0]
prefix 2 suffix ranks [0 0] matches the second pattern
prefix 3 suffix ranks [0 1] matches the first pattern
```

The traced suffixes give output lines 2 and 3.

## Code

**Input, output and the wavelet tree.** One tree answers every range count with two prefix arrays per level.

```nim
const flushBlockBytes = 1 shl 17

type
  ChildEntry = object
    label: int
    child: int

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

type WaveletTree = object
  levels: int
  prefixOnes: seq[seq[int32]]
  zeroTotals: seq[int32]

proc buildWavelet(values: seq[int], universe: int): WaveletTree =
  var levels = 0
  var range = universe
  while range > 1:
    range = range shr 1
    levels += 1
  result.levels = levels
  result.prefixOnes = newSeq[seq[int32]](levels)
  result.zeroTotals = newSeq[int32](levels)
  if levels == 0:
    return
  var current = values
  var next = newSeq[int](values.len)
  for level in 0 .. levels - 1:
    let shift = levels - 1 - level
    var prefix = newSeq[int32](values.len + 1)
    var zeroCount = 0
    for valueIndex in 0 .. current.len - 1:
      let bit = (current[valueIndex] shr shift) and 1
      prefix[valueIndex + 1] = prefix[valueIndex] + int32(bit)
      if bit == 0:
        zeroCount += 1
    result.zeroTotals[level] = int32(zeroCount)
    result.prefixOnes[level] = prefix
    var zeroPosition = 0
    var onePosition = zeroCount
    for valueIndex in 0 .. current.len - 1:
      let bit = (current[valueIndex] shr shift) and 1
      if bit == 0:
        next[zeroPosition] = current[valueIndex]
        zeroPosition += 1
      else:
        next[onePosition] = current[valueIndex]
        onePosition += 1
    swap(current, next)

proc countLess(tree: WaveletTree, left: int, right: int, value: int): int =
  if left >= right or value <= 0:
    return 0
  if value >= (1 shl tree.levels):
    return right - left
  var lowIndex = left
  var highIndex = right
  var total = 0
  for level in 0 .. tree.levels - 1:
    let shift = tree.levels - 1 - level
    let onesLow = int(tree.prefixOnes[level][lowIndex])
    let onesHigh = int(tree.prefixOnes[level][highIndex])
    let zerosLow = lowIndex - onesLow
    let zerosHigh = highIndex - onesHigh
    if ((value shr shift) and 1) == 1:
      total += zerosHigh - zerosLow
      lowIndex = int(tree.zeroTotals[level]) + onesLow
      highIndex = int(tree.zeroTotals[level]) + onesHigh
    else:
      lowIndex = zerosLow
      highIndex = zerosHigh
  return total
```

The build makes one stable pass per bit level. A query walks one level per bit and reads two prefix counts.

**Sequences and rank compression.** Every value is replaced by its rank among all values of the test.

```nim
let testCount = nextInt(inputData, scanPos)
for testIndex in 0 .. testCount - 1:
  let sequenceCount = nextInt(inputData, scanPos)
  var textValues = newSeq[int64]()
  var patternValues = newSeq[seq[int64]]()
  for sequenceIndex in 0 .. sequenceCount - 1:
    let lengthValue = nextInt(inputData, scanPos)
    var currentValues = newSeq[int64](lengthValue)
    for valueIndex in 0 .. lengthValue - 1:
      currentValues[valueIndex] = int64(nextInt(inputData, scanPos))
    if sequenceIndex == 0:
      textValues = currentValues
    else:
      patternValues.add currentValues
  var compressed = newSeq[int64]()
  for value in textValues:
    compressed.add value
  for pattern in patternValues:
    for value in pattern:
      compressed.add value
  proc compareValues(leftValue: int64, rightValue: int64): int =
    if leftValue < rightValue:
      return -1
    if leftValue > rightValue:
      return 1
    return 0

  compressed.sort(compareValues)
  var uniqueValues = newSeq[int64]()
  for value in compressed:
    if uniqueValues.len == 0 or uniqueValues[uniqueValues.len - 1] != value:
      uniqueValues.add value
  let valueCount = uniqueValues.len
  var treeSize = 1
  while treeSize < valueCount:
    treeSize = treeSize shl 1
  proc valueRank(value: int64): int =
    var lowIndex = 0
    var highIndex = valueCount - 1
    while lowIndex <= highIndex:
      let middleIndex = (lowIndex + highIndex) div 2
      if uniqueValues[middleIndex] == value:
        return middleIndex
      if uniqueValues[middleIndex] < value:
        lowIndex = middleIndex + 1
      else:
        highIndex = middleIndex - 1
    return valueCount
```

`treeSize` is the next power of two above the value count, so every rank fits in the tree's bit levels.

**Rank trees for patterns and text.** Each pattern gets its own wavelet tree and its edge labels.

```nim
  var patternTrees = newSeq[WaveletTree]()
  var patternActualRanks = newSeq[seq[int]]()
  var patternRanks = newSeq[seq[int]]()
  for pattern in patternValues:
    var actualRanks = newSeq[int](pattern.len)
    for valueIndex in 0 .. pattern.len - 1:
      actualRanks[valueIndex] = valueRank(pattern[valueIndex])
    let tree = buildWavelet(actualRanks, treeSize)
    var ranks = newSeq[int](pattern.len)
    for valueIndex in 0 .. pattern.len - 1:
      ranks[valueIndex] = countLess(tree, 0, valueIndex, actualRanks[valueIndex])
    patternTrees.add tree
    patternActualRanks.add actualRanks
    patternRanks.add ranks
  var textRanks = newSeq[int](textValues.len)
  for valueIndex in 0 .. textValues.len - 1:
    textRanks[valueIndex] = valueRank(textValues[valueIndex])
  let textTree = buildWavelet(textRanks, treeSize)
```

The edge label of a pattern value is its rank among the earlier pattern values. The text tree answers the same question for any text window.

**Trie over rank labels.** A sorted child list gives binary search per edge.

```nim
  var trieDepth = newSeq[int](1)
  var trieFail = newSeq[int](1)
  var triePattern = newSeq[int](1)
  var triePosition = newSeq[int](1)
  var trieTerminal = newSeq[bool](1)
  var trieTerminalLink = newSeq[int](1)
  trieTerminalLink[0] = -1
  var children = newSeq[seq[ChildEntry]](1)
  for patternIndex in 0 .. patternRanks.len - 1:
    var currentNode = 0
    for rankIndex in 0 .. patternRanks[patternIndex].len - 1:
      let labelValue = patternRanks[patternIndex][rankIndex]
      var foundChild = 0
      for entry in children[currentNode]:
        if entry.label == labelValue:
          foundChild = entry.child
          break
      if foundChild == 0:
        foundChild = children.len
        children.add newSeq[ChildEntry]()
        trieDepth.add rankIndex + 1
        trieFail.add 0
        triePattern.add patternIndex
        triePosition.add rankIndex + 1
        trieTerminal.add false
        trieTerminalLink.add -1
        children[currentNode].add ChildEntry(label: labelValue, child: foundChild)
      currentNode = foundChild
      if rankIndex == patternRanks[patternIndex].len - 1:
        trieTerminal[currentNode] = true

  for nodeIndex in 0 .. children.len - 1:
    for entryIndex in 1 .. children[nodeIndex].len - 1:
      let currentEntry = children[nodeIndex][entryIndex]
      var insertAt = entryIndex
      while insertAt > 0 and children[nodeIndex][insertAt - 1].label > currentEntry.label:
        children[nodeIndex][insertAt] = children[nodeIndex][insertAt - 1]
        insertAt -= 1
      children[nodeIndex][insertAt] = currentEntry

  proc findChild(nodeIndex: int, labelValue: int): int =
    let entryList = children[nodeIndex]
    var lowIndex = 0
    var highIndex = entryList.len - 1
    while lowIndex <= highIndex:
      let middleIndex = (lowIndex + highIndex) div 2
      if entryList[middleIndex].label == labelValue:
        return entryList[middleIndex].child
      if entryList[middleIndex].label < labelValue:
        lowIndex = middleIndex + 1
      else:
        highIndex = middleIndex - 1
    return 0
```

Children are sorted once, so each trie step costs one binary search over a short list.

**Failure links.** A failure link reuses the pattern suffix rank structure and needs one range count per candidate.

```nim
  proc smallerInSuffix(patternIndex: int, endPosition: int, windowLength: int, rankValue: int): int =
    if windowLength <= 0:
      return 0
    return countLess(patternTrees[patternIndex], endPosition - windowLength - 1,
                     endPosition - 1, rankValue)

  var queue = newSeq[int]()
  for entry in children[0]:
    trieFail[entry.child] = 0
    queue.add entry.child
  var queueHead = 0
  while queueHead < queue.len:
    let parentNode = queue[queueHead]
    queueHead += 1
    if trieTerminal[parentNode]:
      trieTerminalLink[parentNode] = parentNode
    else:
      trieTerminalLink[parentNode] = trieTerminalLink[trieFail[parentNode]]
    for entry in children[parentNode]:
      let childNode = entry.child
      let patternIndex = triePattern[childNode]
      let endPosition = triePosition[childNode]
      let rankValue = patternActualRanks[patternIndex][endPosition - 1]
      var ancestorNode = trieFail[parentNode]
      var assigned = 0
      if ancestorNode != 0:
        var smallerRank = smallerInSuffix(patternIndex, endPosition, trieDepth[ancestorNode], rankValue)
        while true:
          let candidate = findChild(ancestorNode, smallerRank)
          if candidate != 0:
            assigned = candidate
            break
          ancestorNode = trieFail[ancestorNode]
          if ancestorNode == 0:
            break
          smallerRank = smallerInSuffix(patternIndex, endPosition, trieDepth[ancestorNode], rankValue)
      if assigned == 0:
        assigned = findChild(0, 0)
      trieFail[childNode] = assigned
      queue.add childNode
```

The breadth-first order guarantees that a parent's failure link is known before its children are processed.

**Text scan.** Each text value takes one trie step or a failure jump, and a terminal link prints the position.

```nim
  var stateNode = 0
  for textIndex in 0 .. textValues.len - 1:
    let currentPosition = textIndex + 1
    let currentRank = textRanks[textIndex]
    while true:
      if stateNode == 0:
        let candidate = findChild(0, 0)
        if candidate != 0:
          stateNode = candidate
        break
      let windowLength = trieDepth[stateNode]
      let smallerCount = countLess(textTree, currentPosition - windowLength - 1,
                                   currentPosition - 1, currentRank)
      let candidate = findChild(stateNode, smallerCount)
      if candidate != 0:
        stateNode = candidate
        break
      stateNode = trieFail[stateNode]
    if trieTerminalLink[stateNode] != -1:
      appendOutput($currentPosition)
      outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

The terminal link is separate from the state, so a shorter pattern can still match after a failure jump.

## Complexity

The rank trees replace per-suffix comparisons with logarithmic range counts.

| phase | time | space |
|---|---|---|
| read and parse | O(V) | O(V) |
| sort and compress | O(V log V) | O(V) |
| wavelet build | O(V log σ) | O(V log σ) |
| trie build | O(P) expected, binary search per edge | O(P) |
| failure links | O(P log σ) | O(P) |
| text scan | O(n log σ) plus failure jumps | O(1) extra |

| measure | Big O |
|---|---|
| time | O((n + P + V) log σ) |
| space | O((n + P) log σ) |

Here V is the total input length, n is the text length, P is the total pattern length, and σ is the number of distinct values. Checking every suffix against every pattern would cost O(n * P).

Takeaway: one logarithmic range count per trie step replaces a full suffix comparison.
