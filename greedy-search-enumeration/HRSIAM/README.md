# HRSIAM — Angry Siam (SPOJ)

<https://www.spoj.com/problems/HRSIAM/>

## Problem

Given a difficulty array, score a subarray by walking it left to right: each element adds its difficulty times the angry value for how many times that difficulty has appeared so far in the subarray. Point assignments change one difficulty. Report the score for each range query.

The input gives `N`, the `N` difficulties, the `N` angry values, `Q`, then one `t x y` line per operation. Type 1 asks for the range `[x, y]`. Type 2 sets position `x` to difficulty `y`. Answers print in input order.

| item | bound |
|---|---|
| array size `N` | 1 to 100000 |
| operations `Q` | 1 to 100000 |
| difficulties and angry entries | 1 to 100000 |
| type 1 range | `1 <= x <= y <= N` |
| judge limit | 2000 ms, 1536 MB |

Sample input:

```
8
1 2 3 3 1 1 2 3
1 2 3 4 5 6 7 8
2
1 3 6
1 1 5
```

Sample output:

```
12
14
```

## Idea

Walking a range again for every query repeats the same counting, like re-reading a whole shopping list to answer one question. Keep one window of positions and one point in time, and slide each of them one step at a time. Every step updates the running score with one multiplication.

The algorithm is Mo's algorithm with modifications. A query is a point `(l, r, t)` in three dimensions. Sorting queries along a 3D Hilbert curve keeps consecutive points close, so the window and the time pointer travel little. Each pointer move costs constant time. Scanning a whole range per query costs its length instead.

## Why It Works

1. A value `d` that appears `c` times in the window adds `d * angry[1] + ... + d * angry[c]`, which is `d` times the prefix sum of the first `c` angry values.
2. Adding one position of difficulty `d` raises its count from `c` to `c + 1` and adds `d * angry[c + 1]`.
3. Removing one position lowers the count and subtracts `d * angry[c]`.
4. A change inside the window is a remove followed by an add. A change outside only edits the working array.
5. Applying changes in time order and undoing them in reverse order keeps the working array correct at every query.
6. The Hilbert key orders by `l`, `r`, and `t` together, so total pointer travel stays bounded.

| term | meaning |
|---|---|
| `d` | difficulty of one array position |
| `c` | how many times `d` appears in the current window |
| `d * angry[c]` | score added by the `c`-th occurrence of `d` |
| `activeSum` | score of the current window |
| `activeTime` | number of modifications currently applied |

The worked example uses the sample array and its angry values.

| query | difficulties | counts | arithmetic | answer |
|---|---|---|---|---|
| 3 to 6 | 3, 3, 1, 1 | 3 twice, 1 twice | 3x1 + 3x2 + 1x1 + 1x2 | 12 |
| 1 to 5 | 1, 2, 3, 3, 1 | 1 twice, 2 once, 3 twice | 1x1 + 2x1 + 3x1 + 3x2 + 1x2 | 14 |

The running total uses 64-bit integers because one window can add up to about 10^15. Counts fit in a plain integer because no count exceeds `N`.

## Code

**Ordering.** A compact form of Skilling's Hilbert transform maps `(l, r, t)` to one 64-bit key.

```nim
import algorithm

const flushBlockBytes = 1 shl 17
const hilbertBits = 17

type QueryRecord = object
  leftEnd: int
  rightEnd: int
  timeIndex: int
  answerIndex: int
  orderKey: int64

proc hilbertDistance(first, second, third: int): int64 =
  var a = first
  var b = second
  var c = third
  var q = 1 shl (hilbertBits - 1)
  while q > 1:
    let mask = q - 1
    if (a and q) != 0:
      a = a xor mask
    if (b and q) != 0:
      a = a xor mask
    else:
      var swap = (a xor b) and mask
      a = a xor swap
      b = b xor swap
    if (c and q) != 0:
      a = a xor mask
    else:
      var swapOther = (a xor c) and mask
      a = a xor swapOther
      c = c xor swapOther
    q = q shr 1
  b = b xor a
  c = c xor b
  var flip = 0
  q = 1 shl (hilbertBits - 1)
  while q > 1:
    if (c and q) != 0:
      flip = flip xor (q - 1)
    q = q shr 1
  a = a xor flip
  b = b xor flip
  c = c xor flip
  var key: int64 = 0
  var bit = 0
  while bit < hilbertBits:
    key = key or (int64((a shr bit) and 1) shl (3 * bit + 2))
    key = key or (int64((b shr bit) and 1) shl (3 * bit + 1))
    key = key or (int64((c shr bit) and 1) shl (3 * bit))
    bit += 1
  return key
```

The transform runs 17 bit rounds, since every coordinate is below 2^17. The interleave puts `l`, `r`, and `t` into one integer. Sorting by that integer is a single comparison.

**Reading.** The scanner walks one input buffer and skips every non-digit byte.

```nim
proc compareQueryRecords(leftQuery, rightQuery: QueryRecord): int =
  if leftQuery.orderKey < rightQuery.orderKey:
    return -1
  if leftQuery.orderKey > rightQuery.orderKey:
    return 1
  return 0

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
```

The whole stream is read once, so blank lines and Windows line endings cost nothing. The digit value is the byte value minus 48. Answers collect in one buffer and flush in blocks.

**Parsing.** Type 1 lines become queries with the current update count as their time. Type 2 lines store both the old and the new difficulty.

```nim
let problemCount = nextInt(inputData, scanPos)
var currentValues = newSeq[int](problemCount + 1)
var initialValues = newSeq[int](problemCount + 1)
var maxDifficulty = 0
for position in 1 .. problemCount:
  currentValues[position] = nextInt(inputData, scanPos)
  initialValues[position] = currentValues[position]
  if currentValues[position] > maxDifficulty:
    maxDifficulty = currentValues[position]
var angerValues = newSeq[int](problemCount + 1)
for position in 1 .. problemCount:
  angerValues[position] = nextInt(inputData, scanPos)
let operationCount = nextInt(inputData, scanPos)

var queryRecords = newSeq[QueryRecord]()
var modificationPositions = newSeq[int]()
var modificationOldValues = newSeq[int]()
var modificationNewValues = newSeq[int]()
modificationPositions.add 0
modificationOldValues.add 0
modificationNewValues.add 0
var updateCount = 0
for operationIndex in 0 .. operationCount - 1:
  let operationType = nextInt(inputData, scanPos)
  let firstValue = nextInt(inputData, scanPos)
  let secondValue = nextInt(inputData, scanPos)
  if operationType == 1:
    queryRecords.add QueryRecord(leftEnd: firstValue, rightEnd: secondValue, timeIndex: updateCount,
                                 answerIndex: queryRecords.len, orderKey: 0)
  else:
    updateCount += 1
    modificationPositions.add firstValue
    modificationOldValues.add currentValues[firstValue]
    modificationNewValues.add secondValue
    currentValues[firstValue] = secondValue
    if secondValue > maxDifficulty:
      maxDifficulty = secondValue

var workValues = newSeq[int](problemCount + 1)
for position in 1 .. problemCount:
  workValues[position] = initialValues[position]

for queryIndex in 0 .. queryRecords.len - 1:
  queryRecords[queryIndex].orderKey = hilbertDistance(
    queryRecords[queryIndex].leftEnd - 1,
    queryRecords[queryIndex].rightEnd - 1,
    queryRecords[queryIndex].timeIndex)
queryRecords.sort(compareQueryRecords)
```

`answerIndex` restores the original query order after sorting. `maxDifficulty` sizes the count array to the largest difficulty that ever appears.

**Window updates.** Two helpers move the score by one occurrence, and two more apply or undo one modification.

```nim
var occurrenceCounts = newSeq[int](maxDifficulty + 1)
var activeSum: int64 = 0
var activeLeft = 1
var activeRight = 0
var activeTime = 0

{.push checks: off.}
proc addPosition(position: int) {.inline.} =
  let difficulty = workValues[position]
  occurrenceCounts[difficulty] += 1
  activeSum = activeSum + int64(difficulty) * int64(angerValues[occurrenceCounts[difficulty]])

proc removePosition(position: int) {.inline.} =
  let difficulty = workValues[position]
  occurrenceCounts[difficulty] -= 1
  activeSum = activeSum - int64(difficulty) * int64(angerValues[occurrenceCounts[difficulty] + 1])
```

Adding reads the new count, removing reads the old one. The hot section turns off runtime index checks; every index stays inside its array by construction.

```nim
proc applyModification(timeIndex: int) {.inline.} =
  let position = modificationPositions[timeIndex]
  let replacement = modificationNewValues[timeIndex]
  if position >= activeLeft and position <= activeRight:
    removePosition(position)
    workValues[position] = replacement
    addPosition(position)
  else:
    workValues[position] = replacement

proc revertModification(timeIndex: int) {.inline.} =
  let position = modificationPositions[timeIndex]
  let previous = modificationOldValues[timeIndex]
  if position >= activeLeft and position <= activeRight:
    removePosition(position)
    workValues[position] = previous
    addPosition(position)
  else:
    workValues[position] = previous
```

A change inside the window updates the score at once. A change outside only edits the working array, so a later window move sees the right value.

**Sweep.** Time moves first, then the four window edges. Answers are stored by original index.

```nim
proc runSweep() =
  var answerValues = newSeq[int64](queryRecords.len)
  for queryRecord in queryRecords:
    while activeTime < queryRecord.timeIndex:
      activeTime += 1
      applyModification(activeTime)
    while activeTime > queryRecord.timeIndex:
      revertModification(activeTime)
      activeTime -= 1
    while activeLeft > queryRecord.leftEnd:
      activeLeft -= 1
      addPosition(activeLeft)
    while activeRight < queryRecord.rightEnd:
      activeRight += 1
      addPosition(activeRight)
    while activeLeft < queryRecord.leftEnd:
      removePosition(activeLeft)
      activeLeft += 1
    while activeRight > queryRecord.rightEnd:
      removePosition(activeRight)
      activeRight -= 1
    answerValues[queryRecord.answerIndex] = activeSum
  for answerValue in answerValues:
    appendOutput($answerValue)
    appendOutput("\n")

{.pop.}

runSweep()
stdout.write outputBuffer
outputBuffer.setLen 0
```

Each loop condition compares one pointer with one target. Every pass through a body changes the score in constant time. The final write flushes the remaining buffer once.

## Complexity

| phase | time | space |
|---|---|---|
| parsing | one pass over `N` and `Q` | arrays of size `N` and `Q` |
| sort | `O(Q log Q)` | one key per query |
| sweep | `O((N + Q)^(5/3))` pointer moves | counts of size `maxDifficulty` |
| output | one pass over the answers | one flush buffer |

| measure | Big O |
|---|---|
| time | `O((N + Q)^(5/3))` |
| space | `O(N + Q + maxDifficulty)` |

The exponent matches the usual three-dimensional Mo bound: block width `(N + Q)^(2/3)` and `Q` queries give `(N + Q)^(5/3)` pointer moves. A naive scan of every range is `O(NQ)`. The Hilbert order turns those repeated scans into a bounded walk over one window.
