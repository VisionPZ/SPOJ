# HJB — Segmentation (SPOJ)
<https://www.spoj.com/problems/HJB/>

## Problem

Count pairs of non-overlapping segments where the first lies before the second and its minimum is at most the second minimum. Return the count modulo 1000000007.

Input has one case: a length `n`, then `n` array values. Output one integer, the goodness of the array.

| item | bound |
|---|---|
| length n | 1 to 500000 |
| value A_i | 0 to 1000000000 |
| answer | modulo 1000000007 |
| judge limit | 2000 ms, 1536 MB |

The array length drives the design, since the number of segments grows quadratically.

Sample input:

```
5
5 3 0 9 8
```

Sample output:

```
21
```

## Idea

Each boundary between two array cells splits the array into a left part and a right part. Picture a turnstile: count left segments that have already entered, then match them with right segments that start at the boundary.

A monotonic stack groups segments by their minimum value. In one scan, each group is created once and removed once, so there are O(n) groups. A Fenwick tree over compressed values counts left segments whose minimum is small enough.

The sweep needs left counts for every boundary and right groups at that boundary. Left counts change over time, so the program stores them as a quadratic function in the boundary index. Each right group contributes the difference of that function at two times.

Trying all segment pairs costs O(n⁴). The stack and tree reduce the work to O(n log n).

Takeaway: group segments by minimum, then count eligible pairs with a sweep.

## Why It Works

1. A segment ending at b has a minimum equal to one of the values on the increasing stack after position b.
2. A stack group stores a minimum rank and the number of segments with that minimum.
3. Each group is created once, then popped once, so both scans produce O(n) groups.
4. A left group is active for a range of ending positions. Its contribution to a boundary c is a linear function of c until its range ends, then constant.
5. Summing those linear pieces gives a quadratic prefix function for each value rank.
6. A right group is active for a range of starting positions. Its contribution is the quadratic function at the range end minus the value immediately before the range start.
7. Two radix passes on 16-bit digits order positions by value, so ranks come from one linear pass over that order.
8. Modulo arithmetic keeps every term below 64-bit even when products reach n².

| term | meaning |
|---|---|
| `ranks` | compressed value rank of each array entry |
| `LeftEvent` | change of slope and constant at one boundary |
| `RightEvent` | right group and the sign of its prefix term |
| `coefficientTree` | Fenwick tree of slope, linear and constant terms |
| `goodness` | accumulated answer modulo the modulus |

The sample splits at four boundaries.

```
A = [5, 3, 0, 9, 8]
boundary after 1: right segment minima 9, 8 -> 3 pairs
boundary after 2: right segment minima 9, 8 -> 6 pairs
boundary after 3: right segment minima 9, 8 -> 9 pairs
boundary after 4: right segment minimum 8 -> 3 pairs
total = 3 + 6 + 9 + 3 = 21
```

Equal values use strict pops in one scan and tie-break implicitly, so each segment maps to exactly one group.

## Code

**Input and helpers.** One read pass, a block buffer, and two modular reductions.

```nim
{.push checks: off.}

const flushBlockBytes = 1 shl 17
const answerMod = 1000000007
const halfMod = 500000004
const radixBits = 16
const radixSize = 1 shl radixBits
const radixMask = radixSize - 1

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

proc reduceMod(value: int64): int64 =
  var remainder = value mod int64(answerMod)
  if remainder < 0:
    remainder += int64(answerMod)
  return remainder
```

The pragma turns off runtime checks for this module, so the tree walk stays tight. `nextInt` skips any byte that is not a digit. `reduceMod` keeps a signed value inside the modulus range.

**Event records.** Two event types connect the scans to the sweep.

```nim
type LeftEvent = object
  valueRank: int32
  deltaSlope: int32
  nextEvent: int32
  deltaConstant: int64

type RightEvent = object
  valueRank: int32
  groupCount: int32
  sign: int32
  nextEvent: int32

type Polynomial = object
  slope: int64
  linear: int64
  constant: int64

proc addLeftEvent(eventList: ptr UncheckedArray[LeftEvent], headList: var seq[int],
                  eventCount: var int, eventTime: int, valueRank: int,
                  deltaSlope: int, deltaConstant: int) =
  if eventTime > headList.len - 4:
    return
  var newEvent: LeftEvent
  newEvent.valueRank = int32(valueRank)
  newEvent.deltaSlope = int32(deltaSlope)
  newEvent.deltaConstant = int64(deltaConstant)
  newEvent.nextEvent = int32(headList[eventTime])
  eventList[eventCount] = newEvent
  headList[eventTime] = eventCount
  eventCount += 1

proc addRightEvent(eventList: ptr UncheckedArray[RightEvent], headList: var seq[int],
                   eventCount: var int, eventTime: int, valueRank: int,
                   groupCount: int, sign: int) =
  var newEvent: RightEvent
  newEvent.valueRank = int32(valueRank)
  newEvent.groupCount = int32(groupCount)
  newEvent.sign = int32(sign)
  newEvent.nextEvent = int32(headList[eventTime])
  eventList[eventCount] = newEvent
  headList[eventTime] = eventCount
  eventCount += 1
```

Events live in one flat array per side, with the next index as a link. Each insert is O(1) and no nested sequence is needed. Times past the last boundary are dropped because the sweep never reaches them.

**Compression.** Values map to ranks from 1 upward.

```nim
proc sortByDigit(values, source: seq[int], target: var seq[int],
                 bucket: var seq[int], shift: int, itemCount: int) =
  for index in 0 .. radixSize:
    bucket[index] = 0
  for position in 0 .. itemCount - 1:
    let digit = (values[source[position]] shr shift) and radixMask
    bucket[digit + 1] += 1
  for index in 1 .. radixSize:
    bucket[index] += bucket[index - 1]
  for position in 0 .. itemCount - 1:
    let item = source[position]
    let digit = (values[item] shr shift) and radixMask
    target[bucket[digit]] = item
    bucket[digit] += 1

let elementCount = nextInt(inputData, scanPos)
var values = newSeq[int](elementCount)
for elementIndex in 0 .. elementCount - 1:
  values[elementIndex] = nextInt(inputData, scanPos)

var order = newSeq[int](elementCount)
var scratchOrder = newSeq[int](elementCount)
var bucket = newSeq[int](radixSize + 2)
for position in 0 .. elementCount - 1:
  order[position] = position
sortByDigit(values, order, scratchOrder, bucket, 0, elementCount)
sortByDigit(values, scratchOrder, order, bucket, radixBits, elementCount)

var ranks = newSeq[int](elementCount)
var uniqueCount = 0
var previousValue = -1
for position in 0 .. elementCount - 1:
  let item = order[position]
  let currentValue = values[item]
  if currentValue != previousValue:
    uniqueCount += 1
    previousValue = currentValue
  ranks[item] = uniqueCount
```

Two stable counting sorts on 16-bit digits sort the positions by value in O(n) time. One pass over that order assigns ranks, so equal values share a rank. The bucket table has a fixed size of 65538 entries.

**Left scan.** A forward stack creates left events.

```nim
var leftHead = newSeq[int](elementCount + 4)
var rightHead = newSeq[int](elementCount + 4)
for index in 0 .. elementCount + 3:
  leftHead[index] = -1
  rightHead[index] = -1
var leftEvents = newSeq[LeftEvent](2 * elementCount + 2)
var rightEvents = newSeq[RightEvent](2 * elementCount + 2)
var leftEventCount = 0
var rightEventCount = 0
let leftEventBase = cast[ptr UncheckedArray[LeftEvent]](addr leftEvents[0])
let rightEventBase = cast[ptr UncheckedArray[RightEvent]](addr rightEvents[0])

var stackValues = newSeq[int](elementCount)
var stackCounts = newSeq[int](elementCount)
var stackStarts = newSeq[int](elementCount)
var stackTop = 0
for boundary in 0 .. elementCount - 1:
  let currentRank = ranks[boundary]
  var groupCount = 1
  while stackTop > 0 and stackValues[stackTop - 1] > currentRank:
    stackTop -= 1
    let oldRank = stackValues[stackTop]
    let oldCount = stackCounts[stackTop]
    let firstBoundary = stackStarts[stackTop]
    let lastBoundary = boundary - 1
    addLeftEvent(leftEventBase, leftHead, leftEventCount, firstBoundary + 2,
                 oldRank, oldCount, -oldCount * (firstBoundary + 1))
    addLeftEvent(leftEventBase, leftHead, leftEventCount, lastBoundary + 2,
                 oldRank, -oldCount, oldCount * (lastBoundary + 2))
    groupCount += oldCount
  stackValues[stackTop] = currentRank
  stackCounts[stackTop] = groupCount
  stackStarts[stackTop] = boundary
  stackTop += 1
while stackTop > 0:
  stackTop -= 1
  let lastBoundary = elementCount - 1
  let firstBoundary = stackStarts[stackTop]
  addLeftEvent(leftEventBase, leftHead, leftEventCount, firstBoundary + 2,
               stackValues[stackTop], stackCounts[stackTop],
               -stackCounts[stackTop] * (firstBoundary + 1))
  addLeftEvent(leftEventBase, leftHead, leftEventCount, lastBoundary + 2,
               stackValues[stackTop], -stackCounts[stackTop],
               stackCounts[stackTop] * (lastBoundary + 2))
```

Popped groups keep their counts inside the new group. Two events per group mark when its slope begins and when it flattens.

**Right scan.** A backward stack creates right events.

```nim
var rightValues = newSeq[int](elementCount)
var rightCounts = newSeq[int](elementCount)
var rightStarts = newSeq[int](elementCount)
var rightTop = 0
for position in countdown(elementCount - 1, 0):
  let currentRank = ranks[position]
  var groupCount = 1
  while rightTop > 0 and rightValues[rightTop - 1] > currentRank:
    rightTop -= 1
    let oldRank = rightValues[rightTop]
    let oldCount = rightCounts[rightTop]
    let creationIndex = rightStarts[rightTop]
    let firstStart = position + 2
    let lastStart = creationIndex + 1
    if firstStart - 1 >= 1:
      addRightEvent(rightEventBase, rightHead, rightEventCount, firstStart - 1,
                    oldRank, oldCount, -1)
    addRightEvent(rightEventBase, rightHead, rightEventCount, lastStart,
                  oldRank, oldCount, 1)
    groupCount += oldCount
  rightValues[rightTop] = currentRank
  rightCounts[rightTop] = groupCount
  rightStarts[rightTop] = position
  rightTop += 1
while rightTop > 0:
  rightTop -= 1
  addRightEvent(rightEventBase, rightHead, rightEventCount,
                rightStarts[rightTop] + 1, rightValues[rightTop],
                rightCounts[rightTop], 1)
```

Each right group has an active range of starting positions. Two events subtract the prefix value before the range and add it at the end.

**Fenwick polynomial.** One tree stores the three coefficients of the quadratic prefix function.

```nim
let treeSize = uniqueCount + 3
var coefficientTree = newSeq[Polynomial](treeSize + 2)
let treeBase = cast[ptr UncheckedArray[Polynomial]](addr coefficientTree[0])
let treeLength = coefficientTree.len

proc addCoefficients(valueRank: int, slopeDelta: int64, linearDelta: int64,
                     constantDelta: int64) =
  var cursor = valueRank
  while cursor < treeLength:
    treeBase[cursor].slope += slopeDelta
    treeBase[cursor].linear += linearDelta
    treeBase[cursor].constant += constantDelta
    cursor += cursor and -cursor

proc updatePolynomial(valueRank: int, deltaSlope: int, deltaConstant: int,
                      eventTime: int) =
  var slopeDelta = int64(deltaSlope)
  if slopeDelta < 0:
    slopeDelta += int64(answerMod)
  var linearDelta = int64(deltaSlope) + 2 * int64(deltaConstant)
  linearDelta = linearDelta mod int64(answerMod)
  if linearDelta < 0:
    linearDelta += int64(answerMod)
  var constantDelta = -int64(deltaSlope) * int64(eventTime) *
                      int64(eventTime - 1) +
                      2 * int64(deltaConstant) * int64(1 - eventTime)
  constantDelta = constantDelta mod int64(answerMod)
  if constantDelta < 0:
    constantDelta += int64(answerMod)
  addCoefficients(valueRank, slopeDelta, linearDelta, constantDelta)
```

The stored function is twice the prefix sum, so all coefficients stay integral. Updates are point adds, and a query sums ranks up to the needed value. The raw pointer removes the repeated sequence load from the inner loop.

**Final sweep.** Time moves left to right, applying events and accumulating pairs.

```nim
var goodness: int64 = 0
for boundary in 1 .. elementCount:
  var leftCursor = leftHead[boundary]
  while leftCursor != -1:
    let currentEvent = leftEventBase[leftCursor]
    updatePolynomial(int(currentEvent.valueRank), int(currentEvent.deltaSlope),
                     int(currentEvent.deltaConstant), boundary)
    leftCursor = int(currentEvent.nextEvent)
  var rightCursor = rightHead[boundary]
  let timeSquared = (int64(boundary) * int64(boundary)) mod int64(answerMod)
  while rightCursor != -1:
    let currentEvent = rightEventBase[rightCursor]
    var cursor = int(currentEvent.valueRank)
    var slope: int64 = 0
    var linear: int64 = 0
    var constant: int64 = 0
    while cursor > 0:
      slope += treeBase[cursor].slope
      linear += treeBase[cursor].linear
      constant += treeBase[cursor].constant
      cursor -= cursor and -cursor
    slope = slope mod int64(answerMod)
    linear = linear mod int64(answerMod)
    constant = constant mod int64(answerMod)
    let prefixTotal = (slope * timeSquared + linear * int64(boundary) +
                       constant) mod int64(answerMod)
    let weight = reduceMod(int64(currentEvent.groupCount) *
                           int64(currentEvent.sign) * int64(halfMod))
    goodness = (goodness + weight * prefixTotal) mod int64(answerMod)
    rightCursor = int(currentEvent.nextEvent)

appendOutput($goodness)
outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

Left events are applied before right queries at the same time. `timeSquared` is computed once per boundary, and one modular reduction per query restores the true prefix count. The answer is written once.

## Complexity

Both stacks create O(n) events, and each event costs one logarithmic tree update.

| phase | time | space |
|---|---|---|
| input and ranking | O(n) radix passes | values, ranks, order |
| left and right stacks | O(n) amortized | O(n) events |
| sweep and Fenwick | O(n log n) | one tree of three coefficients |
| output | one line | block buffer |

The sweep dominates, with O(n log n) time and O(n) space.

| measure | Big O |
|---|---|
| time | O(n log n) |
| space | O(n) |

Enumerating all segment pairs costs O(n⁴). Grouping by minimum turns the count into a small number of events.

Takeaway: one sweep over boundaries and one tree over values solve the whole array.
