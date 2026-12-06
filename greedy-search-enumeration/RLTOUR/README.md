# RLTOUR — Robert Langdon & Florence (SPOJ)

<https://www.spoj.com/problems/RLTOUR/>

## Problem

A set of Russian dolls has heights H, and a list C gives, for each place in the line, how many earlier dolls can contain the doll that ends up there. Rearrange the heights so the finished line reproduces every count. A valid arrangement always exists.

Doll B fits inside doll A when the height of A is at least the height of B. Equal heights can contain each other.

Input starts with the case count T. Each case gives N, then N heights in any order, then N containment counts in line order.

Output the heights in line order, separated by spaces, one line per case.

| item | bound |
|---|---|
| cases T | 1 to 500 |
| dolls N | 1 to 500 |
| height H[i] | 1 to 1000000000 |
| judge limit | 2000 ms, 1536 MB |

Small N lets each case rebuild the line in quadratic time.

Sample input:

```
2
3
12 13 14
0 0 2
3
12 14 13
0 1 0
```

Sample output:

```
13 14 12
13 12 14
```

## Idea

Fill the line from the last place to the first, like seating the tallest guests at the back of a row.

The count plus one is a rank. At place i, it names the (C[i]+1)-th tallest doll still unplaced. Pick that doll, write its height, remove it, and step one place left.

The rank can land inside a group of equal heights, and every member of that group gives the same answer, so the group is enough.

Sorting the heights once and keeping one counter per distinct height turns each pick into an order-statistic query. A Fenwick tree finds the rank in logarithmic time and updates the counter after the removal. Trying every permutation instead is factorial in N.

## Why It Works

1. A doll fits inside an earlier doll exactly when that earlier height is at least its own.
2. The count at place i therefore counts earlier dolls whose height is at least the height at place i.
3. Adding the doll itself gives a total of C[i]+1 prefix dolls at least that tall.
4. Reading right to left, the unplaced dolls are exactly the prefix ending at place i.
5. Among the unplaced dolls, the (C[i]+1)-th tallest is therefore a doll of the right height.
6. Equal heights act as one group, so the rank may stop anywhere inside that group.
7. Placing one doll and removing it leaves the same relation for the next place to the left.

| term | meaning |
|---|---|
| `sortedHeights` | given heights ordered from shortest to tallest |
| `containersBefore` | count of earlier dolls that contain each place |
| `groupValues` | distinct heights in increasing order |
| `groupSizes` | number of dolls at each distinct height |
| `aliveTree` | Fenwick tree of unplaced dolls per height group |
| `rank` | count plus one for the current place |
| `fromSmallest` | rank measured from the shortest unplaced doll |
| `arrangement` | rebuilt heights in line order |

The table names the values used for one placement.

A script-traced run on the first sample case shows the forced choices:

```
remaining sorted: [14, 13, 12]  counts: [0, 0, 2]
position 2: rank 3 -> height 12
position 1: rank 1 -> height 14
position 0: rank 1 -> height 13
reconstructed: [13, 14, 12]
checked counts: [0, 0, 2]
```

Each rank points at one height group, and the rebuilt line reproduces the counts.

Equal heights form one group, so any unplaced doll in that group works.
The sort runs once per case, before any placement.

## Code

**Input and scanner.** The reader loads the height and count arrays for every case.

```nim
const flushBlockBytes = 1 shl 17
const firstDigitValue = 48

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
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The hand scanner reads both arrays in input order.
The output buffer flushes in fixed blocks.
Parsing costs one pass over the input characters.

**Rank rebuild.** The scan sorts heights, builds one group per distinct height, then fills the line from the right.

```nim
let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let dollCount = nextInt(inputData, scanPos)
  var sortedHeights = newSeq[int](dollCount)
  for dollIndex in 0 .. dollCount - 1:
    sortedHeights[dollIndex] = nextInt(inputData, scanPos)
  var containersBefore = newSeq[int](dollCount)
  for dollIndex in 0 .. dollCount - 1:
    containersBefore[dollIndex] = nextInt(inputData, scanPos)
  for sortIndex in 1 .. dollCount - 1:
    let currentHeight = sortedHeights[sortIndex]
    var previousIndex = sortIndex - 1
    while previousIndex >= 0:
      if sortedHeights[previousIndex] <= currentHeight:
        break
      sortedHeights[previousIndex + 1] = sortedHeights[previousIndex]
      previousIndex -= 1
    sortedHeights[previousIndex + 1] = currentHeight
  var groupValues = newSeq[int](dollCount)
  var groupSizes = newSeq[int](dollCount)
  var groupCount = 0
  for heightIndex in 0 .. dollCount - 1:
    if heightIndex == 0 or sortedHeights[heightIndex] != sortedHeights[heightIndex - 1]:
      groupValues[groupCount] = sortedHeights[heightIndex]
      groupSizes[groupCount] = 1
      groupCount += 1
    else:
      groupSizes[groupCount - 1] += 1
  var aliveTree = newSeq[int](groupCount + 1)
  for groupIndex in 0 .. groupCount - 1:
    aliveTree[groupIndex + 1] = groupSizes[groupIndex]
  for treeIndex in 1 .. groupCount:
    let parentIndex = treeIndex + (treeIndex and (-treeIndex))
    if parentIndex <= groupCount:
      aliveTree[parentIndex] += aliveTree[treeIndex]
  var arrangement = newSeq[int](dollCount)
  var remainingCount = dollCount
  var position = dollCount - 1
  while position >= 0:
    var rank = containersBefore[position] + 1
    if rank > remainingCount:
      rank = remainingCount
    if rank < 1:
      rank = 1
    let fromSmallest = remainingCount - rank + 1
    var bestStep = 1
    while bestStep * 2 <= groupCount:
      bestStep = bestStep * 2
    var foundIndex = 0
    var prefixCount = 0
    var step = bestStep
    while step > 0:
      let nextIndex = foundIndex + step
      if nextIndex <= groupCount and prefixCount + aliveTree[nextIndex] < fromSmallest:
        foundIndex = nextIndex
        prefixCount += aliveTree[nextIndex]
      step = step shr 1
    arrangement[position] = groupValues[foundIndex]
    var updateIndex = foundIndex + 1
    while updateIndex <= groupCount:
      aliveTree[updateIndex] -= 1
      updateIndex += (updateIndex and (-updateIndex))
    remainingCount -= 1
    position -= 1
  for dollIndex in 0 .. dollCount - 1:
    if dollIndex > 0:
      appendOutput(" ")
    appendOutput($arrangement[dollIndex])
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

The insertion sort orders heights from shortest to tallest.
The group loop counts dolls of each height once per case.
The tree walk converts the rank into a height group, then removes one doll from it.

## Complexity

Each case sorts the heights once, builds the height groups, and answers one rank query per place.

| phase | time | space |
|---|---|---|
| input read | one pass over both arrays | one input string |
| height sort | insertion sort on N heights | one sorted array |
| group build | one pass over N heights | two group arrays |
| rebuild | N queries and N updates on the tree | one tree and one answer array |

The two arrays of N values and the tree dominate space use.

| measure | Big O |
|---|---|
| time | O(N squared) per case |
| space | O(N) |

Testing every permutation would be factorial in N.
The rank query stays logarithmic and the sort stays quadratic, which fits the bound of 500 dolls.
