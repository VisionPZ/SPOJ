# UNTITLE1 — Untitled Problem II (SPOJ)

<https://www.spoj.com/problems/UNTITLE1/>

## Problem

A signed array changes under range additions, and each query asks for the largest prefix sum `S_i` whose index lies in a given range. Here `S_i` is the sum of entries `1` through `i`.

Input gives N, then N array values, then M operations. An update `0 x y k` adds `k` to entries `x` through `y`. A query `1 x y` asks for the maximum `S_i` with `x <= i <= y`. Output one line per query.

| item | bound |
|---|---|
| array length N | up to 50000 |
| operations M | up to 50000 |
| array and increment values | -10000 to 10000 |
| judge limit | 1000 ms, 1536 MB |

Both N and M reach 50000, so each operation needs sublinear work.

Sample input:

```
5
238 -9622 5181 202 -6943
5
1 3 4
0 5 5 4846
1 3 5
0 3 5 -7471
1 3 3
```

Sample output:

```
-4001
-4001
-11674
```

## Idea

Picture each block as a stack of cards. Adding the same number to every card tilts the whole stack; the tallest point can be found with one lookup instead of re-measuring every card.

The algorithm is sqrt decomposition with a convex hull per block. A whole-block update only changes a lazy value. A whole-block query evaluates that block's upper hull at the lazy value, which finds the best prefix in logarithmic time.

Scanning every entry would cost O(N) per operation. Blocks make each operation cost about O(512) for the two edge blocks plus O(N / 512) whole-block lookups.

## Why It Works

1. The array is split into blocks of 512 entries.
2. Inside a block, prefix sums are written as `P[k] + lazy * k`, where `P[k]` sums the stored entries and `lazy` is the block tag.
3. For a fixed `lazy`, the best `k` is the point of the block's upper hull of `(k, P[k])` with the largest `P[k] + lazy * k`.
4. Adding the same increment to a whole block changes only `lazy`; the hull stays valid.
5. A partial update touches at most 512 stored entries and rebuilds that block's hull.
6. A query combines whole-block maxima with the sum of all earlier blocks.

| term | meaning |
|---|---|
| `blockWidth` | number of entries in one block, fixed at 512 |
| `blockLazy` | increment applied to every entry of a block |
| `blockPrefix` | prefix sums of the stored entries inside one block |
| `hullIndex` | upper-hull offsets for one block |
| `passedTotal` | sum of all entries before the position being measured |

The sample first query reads prefix sums at indices 3 and 4:

```
S3 = 238 - 9622 + 5181 = -4203
S4 = -4203 + 202 = -4001
maximum of S3 and S4 = -4001
```

The third query asks for `S3` after two updates and returns `-11674`.

## Code

**Input and layout.** The scanner accepts negative numbers and the block arrays are sized once.

```nim
const flushBlockBytes = 1 shl 17
const blockWidth = 512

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
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return signValue * value

var sequenceLength = 0
var blockCount = 0
var baseValues = newSeq[int64](0)
var blockOffsets = newSeq[int](0)
var blockLazy = newSeq[int64](0)
var blockTotals = newSeq[int64](0)
var blockPrefix = newSeq[int64](0)
var prefixOffsets = newSeq[int](0)
var hullIndex: seq[seq[int]] = @[]
```

The minus branch handles negative values and updates.
Each block keeps a lazy tag, its prefix sums and its hull.

**Hull and rebuild.** A block rebuild writes prefix sums and the upper hull in one pass.

```nim
proc prefixAt(blockIndex, offsetValue: int): int64 =
  return blockPrefix[prefixOffsets[blockIndex] + offsetValue]

proc rebuildBlock(blockIndex: int) =
  let startIndex = blockOffsets[blockIndex]
  let stopIndex = blockOffsets[blockIndex + 1]
  let blockLength = stopIndex - startIndex
  var runningTotal: int64 = 0
  blockPrefix[prefixOffsets[blockIndex]] = 0
  for offsetValue in 1 .. blockLength:
    runningTotal = runningTotal + baseValues[startIndex + offsetValue - 1]
    blockPrefix[prefixOffsets[blockIndex] + offsetValue] = runningTotal
  blockTotals[blockIndex] = runningTotal
  var hull = newSeq[int](blockLength)
  var hullSize = 0
  for offsetValue in 1 .. blockLength:
    while hullSize >= 2:
      let firstOffset = hull[hullSize - 2]
      let secondOffset = hull[hullSize - 1]
      let firstSpan = int64(secondOffset - firstOffset)
      let secondSpan = int64(offsetValue - secondOffset)
      let firstRise = prefixAt(blockIndex, secondOffset) - prefixAt(blockIndex, firstOffset)
      let secondRise = prefixAt(blockIndex, offsetValue) - prefixAt(blockIndex, secondOffset)
      if firstSpan * secondRise - firstRise * secondSpan >= 0:
        hullSize = hullSize - 1
      else:
        break
    hull[hullSize] = offsetValue
    hullSize = hullSize + 1
  hull.setLen(hullSize)
  hullIndex[blockIndex] = hull

proc hullMaximum(blockIndex: int): int64 =
  let lazyValue = blockLazy[blockIndex]
  let hull = hullIndex[blockIndex]
  var lowIndex = 0
  var highIndex = hull.len - 1
  while lowIndex < highIndex:
    let middleIndex = (lowIndex + highIndex) shr 1
    let leftValue = prefixAt(blockIndex, hull[middleIndex]) +
                    lazyValue * int64(hull[middleIndex])
    let rightValue = prefixAt(blockIndex, hull[middleIndex + 1]) +
                     lazyValue * int64(hull[middleIndex + 1])
    if leftValue <= rightValue:
      lowIndex = middleIndex + 1
    else:
      highIndex = middleIndex
  let chosenOffset = hull[lowIndex]
  return prefixAt(blockIndex, chosenOffset) + lazyValue * int64(chosenOffset)
```

The cross product drops hull points that can never be a maximum.
A whole-block query binary-searches the hull for the best offset.

**Update and query.** Whole blocks change one tag; edge blocks are repacked.

```nim
proc updateRange(leftIndex, rightIndex: int; increment: int64) =
  let firstBlock = leftIndex div blockWidth
  let lastBlock = rightIndex div blockWidth
  if firstBlock == lastBlock:
    for position in leftIndex .. rightIndex:
      baseValues[position] = baseValues[position] + increment
    rebuildBlock(firstBlock)
    return
  let firstStop = blockOffsets[firstBlock + 1]
  for position in leftIndex ..< firstStop:
    baseValues[position] = baseValues[position] + increment
  rebuildBlock(firstBlock)
  for blockIndex in firstBlock + 1 ..< lastBlock:
    blockLazy[blockIndex] = blockLazy[blockIndex] + increment
  let lastStart = blockOffsets[lastBlock]
  for position in lastStart .. rightIndex:
    baseValues[position] = baseValues[position] + increment
  rebuildBlock(lastBlock)

proc queryRange(leftIndex, rightIndex: int): int64 =
  let firstBlock = leftIndex div blockWidth
  let lastBlock = rightIndex div blockWidth
  var passedTotal: int64 = 0
  var bestTotal: int64 = -(1 shl 60)
  for blockIndex in 0 ..< firstBlock:
    passedTotal = passedTotal + blockTotals[blockIndex] +
                  blockLazy[blockIndex] * int64(blockOffsets[blockIndex + 1] -
                                                blockOffsets[blockIndex])
  if firstBlock == lastBlock:
    passedTotal = passedTotal +
                  prefixAt(firstBlock, leftIndex - blockOffsets[firstBlock]) +
                  blockLazy[firstBlock] * int64(leftIndex - blockOffsets[firstBlock])
    for position in leftIndex .. rightIndex:
      passedTotal = passedTotal + baseValues[position] + blockLazy[firstBlock]
      if passedTotal > bestTotal:
        bestTotal = passedTotal
    return bestTotal
  passedTotal = passedTotal +
                prefixAt(firstBlock, leftIndex - blockOffsets[firstBlock]) +
                blockLazy[firstBlock] * int64(leftIndex - blockOffsets[firstBlock])
  let firstStop = blockOffsets[firstBlock + 1]
  for position in leftIndex ..< firstStop:
    passedTotal = passedTotal + baseValues[position] + blockLazy[firstBlock]
    if passedTotal > bestTotal:
      bestTotal = passedTotal
  for blockIndex in firstBlock + 1 ..< lastBlock:
    let candidate = passedTotal + hullMaximum(blockIndex)
    if candidate > bestTotal:
      bestTotal = candidate
    passedTotal = passedTotal + blockTotals[blockIndex] +
                  blockLazy[blockIndex] * int64(blockOffsets[blockIndex + 1] -
                                                blockOffsets[blockIndex])
  let lastStart = blockOffsets[lastBlock]
  for position in lastStart .. rightIndex:
    passedTotal = passedTotal + baseValues[position] + blockLazy[lastBlock]
    if passedTotal > bestTotal:
      bestTotal = passedTotal
  return bestTotal
```

The first partial block starts from the sum of all earlier blocks.
Every full block adds its best hull value and its total, in order.

**Driver.** One input buffer, one output buffer.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

sequenceLength = nextInt(inputData, scanPos)
baseValues = newSeq[int64](sequenceLength)
for position in 0 .. sequenceLength - 1:
  baseValues[position] = int64(nextInt(inputData, scanPos))
blockCount = (sequenceLength + blockWidth - 1) div blockWidth
blockOffsets = newSeq[int](blockCount + 1)
blockLazy = newSeq[int64](blockCount)
blockTotals = newSeq[int64](blockCount)
blockPrefix = newSeq[int64](sequenceLength + blockCount + 1)
prefixOffsets = newSeq[int](blockCount + 1)
hullIndex = newSeq[seq[int]](blockCount)
for blockIndex in 0 .. blockCount - 1:
  blockOffsets[blockIndex] = blockIndex * blockWidth
blockOffsets[blockCount] = sequenceLength
prefixOffsets[0] = 0
for blockIndex in 0 .. blockCount - 1:
  prefixOffsets[blockIndex + 1] = prefixOffsets[blockIndex] +
                                  blockOffsets[blockIndex + 1] - blockOffsets[blockIndex] + 1
for blockIndex in 0 .. blockCount - 1:
  rebuildBlock(blockIndex)

let operationCount = nextInt(inputData, scanPos)
for operationIndex in 0 .. operationCount - 1:
  let operationType = nextInt(inputData, scanPos)
  if operationType == 0:
    let updateLeft = nextInt(inputData, scanPos) - 1
    let updateRight = nextInt(inputData, scanPos) - 1
    let increment = int64(nextInt(inputData, scanPos))
    updateRange(updateLeft, updateRight, increment)
  else:
    let queryLeft = nextInt(inputData, scanPos) - 1
    let queryRight = nextInt(inputData, scanPos) - 1
    appendOutput($queryRange(queryLeft, queryRight))
    outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

Answers accumulate in one buffer and flush at 128 KiB.

## Complexity

Each operation touches at most two edge blocks and all whole blocks between them.

| phase | time | space |
|---|---|---|
| input read | one pass over array and operations | one input string |
| block rebuild | one scan of at most 512 entries | prefix and hull arrays |
| update | two edge scans plus one tag per full block | block tag arrays |
| query | one hull search per full block plus two edge scans | block buffer |

Rebuild work is paid only when a partial update touches a block.

| measure | Big O |
|---|---|
| time | O((N / 512) log 512 + 512) per operation |
| space | O(N) |

A direct per-element scan would cost O(N) per operation.
