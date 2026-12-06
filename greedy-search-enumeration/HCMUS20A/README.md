# HCMUS20A — Magic Schools (SPOJ)

<https://www.spoj.com/problems/HCMUS20A/>

## Problem

A tree of n schools, each blue or white, each with a happiness value. Pick two different schools and take every school on the path between them. The path must hold as many blue schools as white ones. Report the largest happiness sum over all such paths.

Line 1 is n. Line 2 is a string of n characters, each `B` or `W`. Line 3 holds n happiness values. Line 4 holds n-1 numbers, and the i-th one is the parent of school i+1. At least one school of each color exists.

| item | bound |
|---|---|
| schools n | 2 to 100000 |
| colors | `B` or `W`, both present |
| happiness | -100000 to 100000 |
| parent links | `1 <= v_i <= i` |
| judge limit | 1000 ms, 1536 MB |

Sample input:

```
6
BWBBBW
6 0 3 -2 100 5
1 2 2 4 4
```

Sample output:

```
9
```

The best path visits schools 1, 2, 4, and 6.

## Idea

Turn each school into a weight: blue is +1 and white is -1, like balancing a scale. A path holds equal colors exactly when its weights sum to zero, so the task becomes the best-sum zero-weight path. Centroid decomposition splits the tree at its middle school, and each split collects the paths that cross that school. Brute force over all school pairs costs quadratic time, while each school meets only logarithmically many splits. Every path is counted once, at the split that separates its ends.

Cost per school per split: one table lookup and one adjacency scan. Total time is O(n log n).

## Why It Works

1. A path has equal blue and white counts exactly when its signed balance is zero.
2. Each removed centroid splits its component, so every path is counted at the first centroid that separates its ends or lies on it.
3. For a path from the centroid to a school u, call its balance and happiness `currentBalance` and `currentWeight`, both including the centroid.
4. Two arms from the centroid join into a path of balance `currentBalance + partnerBalance - centroidSign`.
5. Zero balance therefore needs `partnerBalance = centroidSign - currentBalance`.
6. The joined happiness is `currentWeight + bestWeight[partner] - centroidHappiness`.
7. A branch merges only after its whole scan, so the two arms never share a branch.

| term | meaning |
|---|---|
| `colorSign` | +1 for blue, -1 for white |
| `currentBalance` | signed balance from the centroid to the current school |
| `targetBalance` | partner balance that makes the joined path zero |
| `bestWeight` | best happiness at a balance over earlier branches |
| `branchWeight` | best happiness at a balance inside the current branch |
| `branchStamp` | mark that keeps branch entries separate |
| `balanceOffset` | shifts negative balances to valid indexes |
| `bestAnswer` | largest balanced path sum found |

A script trace on the sample. Take the centroid 2, whose sign is -1. Branch `{1}` gives balance 0 and weight 6, so the table holds 6 at balance 0. Branch `{4,5,6}` gives school 6 balance -1 and weight 3. The partner balance is `-1 - (-1) = 0`, and the table holds 6 there. The joined sum is `3 + 6 - 0 = 9`, which is the path 6-4-2-1 and matches the sample.

Takeaway: sign the colors, keep the best weight per balance, and split the tree at centroids.

## Code

**Input and scanner.** The stream is read once, then a hand scanner reads each integer.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    pos += 1
  var signValue = 1
  if pos < data.len and data[pos] == '-':
    signValue = -1
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return signValue * value
```

The scanner skips every non-digit, so spaces and line breaks do not matter.
The minus branch is needed because happiness may be negative.
`firstDigitValue` is the character code of zero.

**Parse and build the tree.** Colors come from the raw string; degrees give a flat adjacency list.

```nim
let schoolCount = nextInt(inputData, scanPos)
while scanPos < inputData.len and inputData[scanPos] <= ' ':
  scanPos += 1

var colorSign = newSeq[int8](schoolCount + 1)
for schoolIndex in 1 .. schoolCount:
  if inputData[scanPos] == 'B':
    colorSign[schoolIndex] = 1
  else:
    colorSign[schoolIndex] = -1
  scanPos += 1

var happiness = newSeq[int64](schoolCount + 1)
for schoolIndex in 1 .. schoolCount:
  happiness[schoolIndex] = int64(nextInt(inputData, scanPos))

var parentSchool = newSeq[int32](schoolCount + 1)
var neighborDegree = newSeq[int32](schoolCount + 1)
for childSchool in 2 .. schoolCount:
  let parentValue = nextInt(inputData, scanPos)
  parentSchool[childSchool] = int32(parentValue)
  neighborDegree[parentValue] += 1
  neighborDegree[childSchool] += 1

var adjacencyStart = newSeq[int32](schoolCount + 2)
var runningIndex = 1
for schoolIndex in 1 .. schoolCount:
  adjacencyStart[schoolIndex] = int32(runningIndex)
  runningIndex += int(neighborDegree[schoolIndex])
adjacencyStart[schoolCount + 1] = int32(runningIndex)

var adjacencyTarget = newSeq[int32](2 * schoolCount)
var insertionCursor = newSeq[int32](schoolCount + 2)
for schoolIndex in 1 .. schoolCount:
  insertionCursor[schoolIndex] = adjacencyStart[schoolIndex]
for childSchool in 2 .. schoolCount:
  let parentValue = int(parentSchool[childSchool])
  adjacencyTarget[insertionCursor[parentValue]] = int32(childSchool)
  insertionCursor[parentValue] += 1
  adjacencyTarget[insertionCursor[childSchool]] = int32(parentValue)
  insertionCursor[childSchool] += 1
```

Each school owns a contiguous slice of `adjacencyTarget`.
Degree counting fixes the slice start before the fill pass.
Two directed edges per road keep the walks simple.

**Scratch arrays and balance tables.** All buffers are allocated once.

```nim
var isRemoved = newSeq[bool](schoolCount + 1)
var traversalParent = newSeq[int32](schoolCount + 1)
var subtreeSize = newSeq[int32](schoolCount + 1)
var largestChild = newSeq[int32](schoolCount + 1)
var nodeList = newSeq[int32](schoolCount + 2)
var nodeStack = newSeq[int32](schoolCount + 2)
var balanceStack = newSeq[int32](schoolCount + 2)
var weightStack = newSeq[int64](schoolCount + 2)
var branchList = newSeq[int32](schoolCount + 2)
var touchedList = newSeq[int32](schoolCount + 2)
var componentStart = newSeq[int32](schoolCount + 2)
var componentLength = newSeq[int32](schoolCount + 2)

let balanceOffset = schoolCount + 1
let balanceTableSize = 2 * schoolCount + 3
var bestWeight = newSeq[int64](balanceTableSize)
var bestStamp = newSeq[int32](balanceTableSize)
var branchWeight = newSeq[int64](balanceTableSize)
var branchStamp = newSeq[int32](balanceTableSize)
for index in 0 .. balanceTableSize - 1:
  bestStamp[index] = -1
  branchStamp[index] = -1
```

Balances lie in `-n .. n`, so the offset makes every index valid.
`bestWeight` and `branchWeight` use `int64` because a sum can reach 10^10.
Stamps replace a full table clear on every centroid.

**First component.** One depth-first walk lists every school in visit order.

```nim
var nodeCount = 0
var stackTop = 0
nodeStack[0] = 1
traversalParent[1] = 0
while stackTop >= 0:
  let currentSchool = int(nodeStack[stackTop])
  stackTop -= 1
  nodeList[nodeCount] = int32(currentSchool)
  nodeCount += 1
  subtreeSize[currentSchool] = 1
  largestChild[currentSchool] = 0
  var edgePos = int(adjacencyStart[currentSchool])
  let edgeEnd = int(adjacencyStart[currentSchool + 1])
  while edgePos < edgeEnd:
    let neighborSchool = int(adjacencyTarget[edgePos])
    if neighborSchool != int(traversalParent[currentSchool]) and not isRemoved[neighborSchool]:
      traversalParent[neighborSchool] = int32(currentSchool)
      stackTop += 1
      nodeStack[stackTop] = int32(neighborSchool)
    edgePos += 1

var decompositionTop = 0
componentStart[0] = 0
componentLength[0] = int32(nodeCount)
```

The stack replaces recursion, so a deep chain cannot overflow.
Visit order puts every parent before its children.
The whole list becomes the first component.

**Centroid pick.** Sizes come from the reversed list; the smallest largest part wins.

```nim
while decompositionTop >= 0:
  let startIndex = int(componentStart[decompositionTop])
  let componentTotal = int(componentLength[decompositionTop])
  decompositionTop -= 1

  var centroidSchool = int(nodeList[startIndex])
  var bestSplit = componentTotal + 1
  for reverseIndex in countdown(startIndex + componentTotal - 1, startIndex):
    let currentSchool = int(nodeList[reverseIndex])
    var largestPart = componentTotal - int(subtreeSize[currentSchool])
    if int(largestChild[currentSchool]) > largestPart:
      largestPart = int(largestChild[currentSchool])
    if largestPart < bestSplit:
      bestSplit = largestPart
      centroidSchool = currentSchool
    if reverseIndex > startIndex:
      let parentValue = int(traversalParent[currentSchool])
      subtreeSize[parentValue] += subtreeSize[currentSchool]
      if subtreeSize[currentSchool] > largestChild[parentValue]:
        largestChild[parentValue] = subtreeSize[currentSchool]
```

The reversed order finishes every child before its parent adds its size.
`largestChild` is filled during the same pass, so no edge scan is needed here.
The centroid leaves no part larger than half the component.

**Branch scan.** Each branch is walked once, queried, then merged.

```nim
  isRemoved[centroidSchool] = true
  stampCounter += 1
  let centroidSign = int(colorSign[centroidSchool])
  let centroidHappiness = happiness[centroidSchool]
  let centroidBalance = centroidSign + balanceOffset
  bestWeight[centroidBalance] = centroidHappiness
  bestStamp[centroidBalance] = stampCounter
  var touchedCount = 1
  touchedList[0] = int32(centroidBalance)

  var writeIndex = startIndex
  var centroidEdge = int(adjacencyStart[centroidSchool])
  let centroidEdgeEnd = int(adjacencyStart[centroidSchool + 1])
  while centroidEdge < centroidEdgeEnd:
    let branchSchool = int(adjacencyTarget[centroidEdge])
    centroidEdge += 1
    if isRemoved[branchSchool]:
      continue
    let branchStart = writeIndex
    branchStampCounter += 1
    var branchCount = 0
    var branchTop = 0
    nodeStack[0] = int32(branchSchool)
    balanceStack[0] = int32(centroidSign + int(colorSign[branchSchool]))
    weightStack[0] = centroidHappiness + happiness[branchSchool]
    traversalParent[branchSchool] = int32(centroidSchool)
    while branchTop >= 0:
      let currentSchool = int(nodeStack[branchTop])
      let currentBalance = int(balanceStack[branchTop])
      let currentWeight = weightStack[branchTop]
      branchTop -= 1
      nodeList[writeIndex] = int32(currentSchool)
      writeIndex += 1
      subtreeSize[currentSchool] = 1
      largestChild[currentSchool] = 0
      let targetBalance = centroidSign - currentBalance + balanceOffset
      if bestStamp[targetBalance] == stampCounter:
        let candidateAnswer = currentWeight + bestWeight[targetBalance] - centroidHappiness
        if candidateAnswer > bestAnswer:
          bestAnswer = candidateAnswer
      let storageBalance = currentBalance + balanceOffset
      if branchStamp[storageBalance] != branchStampCounter:
        branchStamp[storageBalance] = branchStampCounter
        branchWeight[storageBalance] = currentWeight
        branchList[branchCount] = int32(storageBalance)
        branchCount += 1
      elif currentWeight > branchWeight[storageBalance]:
        branchWeight[storageBalance] = currentWeight
      var edgePos = int(adjacencyStart[currentSchool])
      let edgeEnd = int(adjacencyStart[currentSchool + 1])
      while edgePos < edgeEnd:
        let neighborSchool = int(adjacencyTarget[edgePos])
        if neighborSchool != int(traversalParent[currentSchool]) and not isRemoved[neighborSchool]:
          traversalParent[neighborSchool] = int32(currentSchool)
          branchTop += 1
          nodeStack[branchTop] = int32(neighborSchool)
          balanceStack[branchTop] = int32(currentBalance + int(colorSign[neighborSchool]))
          weightStack[branchTop] = currentWeight + happiness[neighborSchool]
        edgePos += 1
```

The centroid seeds the table as its own tiny branch, so a path may end there.
Queries read only earlier branches, which keeps both arms in separate branches.
The branch nodes are written back into `nodeList` as the next component.
That written range is pushed as one piece of work.

**Merge, clear, output.** The branch table joins the global table, then the marks reset.

```nim
    for listIndex in 0 .. branchCount - 1:
      let storageBalance = int(branchList[listIndex])
      if bestStamp[storageBalance] != stampCounter or branchWeight[storageBalance] > bestWeight[storageBalance]:
        bestStamp[storageBalance] = stampCounter
        bestWeight[storageBalance] = branchWeight[storageBalance]
        touchedList[touchedCount] = int32(storageBalance)
        touchedCount += 1
    if writeIndex > branchStart:
      decompositionTop += 1
      componentStart[decompositionTop] = int32(branchStart)
      componentLength[decompositionTop] = int32(writeIndex - branchStart)

  for listIndex in 0 .. touchedCount - 1:
    bestStamp[int(touchedList[listIndex])] = -1

var outputBuffer = $bestAnswer
outputBuffer.add '\n'
stdout.write outputBuffer
```

Only the touched entries are cleared, so a big table costs nothing extra.
Each surviving branch becomes a new component on the stack.
The final answer is one buffered write.

## Complexity

Every school appears once per decomposition level, and each level halves the component.

| phase | time | space |
|---|---|---|
| input and tree build | one pass over n | adjacency arrays |
| component list | one pass per level | `nodeList` |
| centroid pick | one pass per level | size arrays |
| branch scan | one pass per level | balance tables |
| output | one line | one buffer |

| measure | Big O |
|---|---|
| time | O(n log n) |
| space | O(n) |

Checking all school pairs would cost O(n^2) time, which is slower.
Centroid decomposition makes every path meet at one separating school, which is the takeaway.
