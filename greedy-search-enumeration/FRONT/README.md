# FRONT — Front (SPOJ)

<https://www.spoj.com/problems/FRONT/>

## Problem

Count the soldiers that sit on the frontline: no other soldier lies at the same or a larger x and the same or a larger y. A soldier disappears from the frontline when another one covers both coordinates.

Input starts with the soldier count. Each later line gives one coordinate pair, and x values arrive in ascending order. No two soldiers share a position.

Output one integer, the number of frontline soldiers.

| item | bound |
|---|---|
| soldiers N | 1 to 1000000 |
| coordinate value | 0 to 1000000000 |
| coordinate pairs | distinct |
| order | x ascending in the input |
| judge limit | 1000 ms, 1536 MB |

The x order lets one right-to-left pass replace a comparison of every pair.

Sample input:

```
6
0 1
1 5
3 5
3 2
4 4
5 1
```

Sample output:

```
3
```

## Idea

Sweep from the right like checking a wall from its far end, and remember the tallest y seen so far. A soldier matters only when its group beats that remembered height, like spotting the last peak on a skyline. Group soldiers with equal x, keep the highest y in each group, and compare that height with the best height to the right. A two-pass radix sort by x covers input that arrives out of order. A pairwise scan would test N squared pairs; the sweep tests each group once.

## Why It Works

1. A soldier is hidden exactly when some soldier to its right has a y at least as large.
2. Equal-x soldiers hide each other except the one with the largest y.
3. That largest y is frontline only if it exceeds the best y from larger x values.
4. Sweeping right to left keeps that best y available in one variable.
5. A two-pass radix sort by x makes the sweep valid even when the order is broken.

| term | meaning |
|---|---|
| `groupX` | x coordinate of the group being processed |
| `groupHeight` | largest y inside that group |
| `bestRightHeight` | largest y among all groups already scanned |
| `frontlineCount` | number of groups that beat the remembered height |

The four rows describe the state carried by the sweep.

A worked example on the sample:

```
x=5 group height 1, bestRightHeight -1 -> frontline
x=4 group height 4, bestRightHeight 1 -> frontline
x=3 group height 5, bestRightHeight 4 -> frontline
x=1 group height 5, bestRightHeight 5 -> hidden
x=0 group height 1, bestRightHeight 5 -> hidden
total frontline = 3
```

The trace matches the three points listed in the sample explanation.

## Code

**Bulk input and the digit scanner.** One buffer takes the whole stream; the scanner reads integers in place.

```nim
const radixBits = 16
const radixSize = 1 shl radixBits
const radixMask = radixSize - 1

type Soldier = object
  coordX: int
  coordY: int

var inputData = newString(1 shl 20)
var usedBytes = 0
while true:
  if usedBytes == inputData.len:
    inputData.setLen(inputData.len * 2)
  let gotBytes = stdin.readBuffer(addr inputData[usedBytes], inputData.len - usedBytes)
  if gotBytes <= 0:
    break
  usedBytes += gotBytes
inputData.setLen(usedBytes)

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

The loop doubles the buffer when it fills, so the bytes are read in blocks, not per line.
The scanner skips every non-digit byte, so blank lines and extra spaces cost nothing.
Coordinates are never negative, so no sign branch is needed.

**Two-pass radix sort by x.** The counting pass is stable, so two 16-bit passes sort 30-bit keys.

```nim
proc radixSortByX(values: var seq[Soldier], scratch: var seq[Soldier]) =
  var bucketStart = newSeq[int](radixSize)
  for shift in [0, radixBits]:
    for bucket in 0 .. radixSize - 1:
      bucketStart[bucket] = 0
    for soldier in values:
      bucketStart[(soldier.coordX shr shift) and radixMask] += 1
    var nextIndex = 0
    for bucket in 0 .. radixSize - 1:
      let bucketCount = bucketStart[bucket]
      bucketStart[bucket] = nextIndex
      nextIndex += bucketCount
    for soldier in values:
      let bucket = (soldier.coordX shr shift) and radixMask
      scratch[bucketStart[bucket]] = soldier
      bucketStart[bucket] += 1
    swap(values, scratch)
```

The first pass orders by the low 16 bits of x, the second by the high bits.
Each pass costs one count and one placement, so the sort is linear, not N log N.
The sort runs only when the order check finds a drop in x, so ordered input skips it.

**Right-to-left scan.** Each equal-x group contributes at most one frontline soldier.

```nim
let soldierCount = nextInt(inputData, scanPos)
var soldiers = newSeq[Soldier](soldierCount)
for soldierIndex in 0 .. soldierCount - 1:
  soldiers[soldierIndex].coordX = nextInt(inputData, scanPos)
  soldiers[soldierIndex].coordY = nextInt(inputData, scanPos)

var needsSorting = false
for soldierIndex in 1 .. soldierCount - 1:
  if soldiers[soldierIndex].coordX < soldiers[soldierIndex - 1].coordX:
    needsSorting = true
    break
if needsSorting:
  var scratch = newSeq[Soldier](soldierCount)
  radixSortByX(soldiers, scratch)

var frontlineCount = 0
var bestRightHeight = -1
var scanIndex = soldierCount - 1
while scanIndex >= 0:
  let groupX = soldiers[scanIndex].coordX
  var groupHeight = -1
  while scanIndex >= 0 and soldiers[scanIndex].coordX == groupX:
    if soldiers[scanIndex].coordY > groupHeight:
      groupHeight = soldiers[scanIndex].coordY
    scanIndex -= 1
  if groupHeight > bestRightHeight:
    frontlineCount += 1
    bestRightHeight = groupHeight

var outputBuffer = ""
outputBuffer.add $frontlineCount
outputBuffer.add '\n'
stdout.write outputBuffer
```

The order check stops at the first drop in x, so sorted input costs one pass.
The inner loop consumes a whole equal-x group at once.
The height comparison uses strict inequality, so a tie with a larger x hides the left soldier.
One number is written after the sweep ends.

## Complexity

The scan visits each soldier once, and the radix sort touches each soldier twice per pass.

| phase | time | space |
|---|---|---|
| input read | one pass over the input bytes | one input string |
| order check | one pass over x values | constant |
| fallback sort | two counting passes over the soldiers | one copy of the soldier array |
| sweep | one pass from right to left | one soldier array |
| output | one line | one small string |

Ordered input skips the sort and stays linear; unordered input pays two linear passes.

| measure | Big O |
|---|---|
| time | O(N) |
| space | O(N) for the coordinate pairs |

Checking every pair would cost O(N squared), which is too large for a million soldiers.
The sweep keeps only the best height to the right of each group.
