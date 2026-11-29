# BONFIRE — Equatorial Bonfire (SPOJ)

<https://www.spoj.com/problems/BONFIRE/>

## Problem

Find the last place on the equator to catch fire and the time it catches. Several bonfires start at given times and longitudes, and fire spreads both ways at a fixed speed.

Input holds at most 10 blocks. Each block gives the speed, the bonfire count `N`, then `N` lines of time and longitude. An empty line follows each block, and `-1` ends the input. Output `time coordinate` with three decimals. When several places tie, choose the first one east of the zero meridian.

| Item | Bound |
|---|---|
| Blocks | at most 10 |
| Bonfires `N` | at most 5000 |
| Speed and times | at most two decimals |
| Longitude | greater than -180 and at most 180 |
| Judge limit | 1.522 s |

The bonfire count sets the cost; a single sweep finds the last place.

The sample case:

```
2
2
1 90
1 -90

10.0
3
1 40
2 45
6 -80

-1
```

```
46.000 0.000
15.500 -175.000
```

## Idea

Unroll the circle into a line and treat each bonfire as a V-shaped flame cone. The arrival time is the lower envelope of those cones, and its highest point is the last place to burn.

Think of several flashlights sweeping along a long corridor from different start times. The darkest spot is where two light edges meet last. Unrolling the corridor makes the wrap-around meeting points visible.

For a position `p`, the nearest weighted start is the minimum of an increasing line and a decreasing line. Prefix minima and suffix minima over sorted cone centres build both lines in `O(N)` after sorting. Takeaway: sort once, then read the envelope's peak from its crossing point.

## Why It Works

Four facts prove the method.

1. Scale longitudes to 0.0001 degree units and multiply every bonfire time by the scaled speed. All arithmetic stays exact in `int64`.
2. Unrolling adds copies at `positionUnits + k × periodUnits` for `k = -1, 0, 1`. For one turn of the circle, these copies include every cone centre that can be nearest.
3. For a copy at `u`, its left branch equals `p + (weightedStart - u)` and its right branch equals `-p + (weightedStart + u)`. Prefix minima of the first term and suffix minima of the second give the envelope at every `p`.
4. The lower envelope rises on one branch and falls on the other, so its maximum sits where the branches cross. A tie in height is broken by the smaller position.

The second sample block gives these exact values:

| Term | Meaning | Value |
|---|---|---|
| `periodUnits` | one full turn | 3 600 000 |
| `weightedStart` for `(1, 40)` | speed × time in units | 100 000 |
| `weightedStart` for `(6, -80)` | same, after wrap to 280° | 600 000 |
| `prefixMin` at centre 40° | best left branch term | -300 000 |
| `suffixMin` at centre 280° | best right branch term | 3 400 000 |
| `crossingTwice` | doubled meeting position | 3 700 000 |
| meeting longitude | halved, then converted | 185° → -175.000 |
| arrival time | from the doubled envelope height | 15.500 |

The two branches meet where fire from 40° at hour 1 and fire from 280° at hour 6 arrive together. The bonfire at 45° is irrelevant because earlier fire reaches it first.

## Code

**Constants and records.** Exact units for positions and weighted starts.

```nim
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const periodUnits = 3600000
const sentinelSpeed = -100

type BonfireEvent = object
  positionUnits: int64
  weightedStart: int64

type EnvelopeCopy = object
  centerUnits: int64
  weightedStart: int64
```

One turn is 360 times 10 000 units. The sentinel equals `-1` after scaling by 100.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos += 1
  return value

proc nextScaled(inputData: string, scanPos: var int): int64 =
  while scanPos < inputData.len and inputData[scanPos] <= ' ': scanPos += 1
  var signValue = 1
  if scanPos < inputData.len and (inputData[scanPos] == '-' or inputData[scanPos] == '+'):
    if inputData[scanPos] == '-': signValue = -1
    scanPos += 1
  var wholePart = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    wholePart = wholePart * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos += 1
  var fractionPart = 0
  var fractionDigits = 0
  if scanPos < inputData.len and inputData[scanPos] == '.':
    scanPos += 1
    while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9' and fractionDigits < 2:
      fractionPart = fractionPart * 10 + int(inputData[scanPos]) - firstDigitValue
      fractionDigits += 1
      scanPos += 1
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9': scanPos += 1
  var scaleFactor = 1
  if fractionDigits == 0: scaleFactor = 100
  elif fractionDigits == 1: scaleFactor = 10
  return int64(signValue) * int64(wholePart * 100 + fractionPart * scaleFactor)

proc appendOutput(outputBuffer: var string, text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

`nextScaled` reads negative longitudes and two decimal places. Blank lines never desync the scanner.

**Two merge sorts.** Explicit comparators keep both compilers happy.

```nim
proc mergeEvents(events: var seq[BonfireEvent], buffer: var seq[BonfireEvent],
                 leftStart, middlePos, rightEnd: int) =
  var leftPos = leftStart
  var rightPos = middlePos
  var writePos = leftStart
  while leftPos < middlePos and rightPos < rightEnd:
    if events[leftPos].positionUnits <= events[rightPos].positionUnits:
      buffer[writePos] = events[leftPos]
      leftPos += 1
    else:
      buffer[writePos] = events[rightPos]
      rightPos += 1
    writePos += 1
  while leftPos < middlePos:
    buffer[writePos] = events[leftPos]
    leftPos += 1
    writePos += 1
  while rightPos < rightEnd:
    buffer[writePos] = events[rightPos]
    rightPos += 1
    writePos += 1

proc sortEvents(events: var seq[BonfireEvent]) =
  if events.len < 2: return
  var buffer = newSeq[BonfireEvent](events.len)
  var blockSize = 1
  while blockSize < events.len:
    var leftStart = 0
    while leftStart + blockSize < events.len:
      let middlePos = leftStart + blockSize
      let rightEnd = min(leftStart + 2 * blockSize, events.len)
      mergeEvents(events, buffer, leftStart, middlePos, rightEnd)
      leftStart = leftStart + 2 * blockSize
    while leftStart < events.len:
      buffer[leftStart] = events[leftStart]
      leftStart += 1
    swap events, buffer
    blockSize = blockSize * 2
```

Events sort by longitude so equal positions become neighbours.

```nim
proc mergeCopies(copies: var seq[EnvelopeCopy], buffer: var seq[EnvelopeCopy],
                 leftStart, middlePos, rightEnd: int) =
  var leftPos = leftStart
  var rightPos = middlePos
  var writePos = leftStart
  while leftPos < middlePos and rightPos < rightEnd:
    if copies[leftPos].centerUnits <= copies[rightPos].centerUnits:
      buffer[writePos] = copies[leftPos]
      leftPos += 1
    else:
      buffer[writePos] = copies[rightPos]
      rightPos += 1
    writePos += 1
  while leftPos < middlePos:
    buffer[writePos] = copies[leftPos]
    leftPos += 1
    writePos += 1
  while rightPos < rightEnd:
    buffer[writePos] = copies[rightPos]
    rightPos += 1
    writePos += 1

proc sortCopies(copies: var seq[EnvelopeCopy]) =
  if copies.len < 2: return
  var buffer = newSeq[EnvelopeCopy](copies.len)
  var blockSize = 1
  while blockSize < copies.len:
    var leftStart = 0
    while leftStart + blockSize < copies.len:
      let middlePos = leftStart + blockSize
      let rightEnd = min(leftStart + 2 * blockSize, copies.len)
      mergeCopies(copies, buffer, leftStart, middlePos, rightEnd)
      leftStart = leftStart + 2 * blockSize
    while leftStart < copies.len:
      buffer[leftStart] = copies[leftStart]
      leftStart += 1
    swap copies, buffer
    blockSize = blockSize * 2
```

Copies sort by unrolled centre. Three copies per position cover one full turn.

**Fixed output.** Integer millis avoid floating formatting.

```nim
proc formatMillis(value: int64): string =
  var signText = ""
  var absoluteValue = value
  if value < 0:
    signText = "-"
    absoluteValue = -value
  var digits = $absoluteValue
  while digits.len < 4: digits = "0" & digits
  let wholeDigits = digits[0 .. digits.len - 4]
  let fractionDigits = digits[digits.len - 3 .. digits.len - 1]
  return signText & wholeDigits & "." & fractionDigits
```

Padding keeps exactly three digits after the decimal point.

**Build the envelope.** Dedupe, unroll, then take prefix and suffix minima.

```nim
  var events = newSeq[BonfireEvent](bonfireCount)
  for eventIndex in 0..<bonfireCount:
    let timeUnits = nextScaled(inputData, scanPos)
    var positionUnits = nextScaled(inputData, scanPos)
    positionUnits = positionUnits * 100
    if positionUnits < 0: positionUnits = positionUnits + periodUnits
    events[eventIndex].positionUnits = positionUnits
    events[eventIndex].weightedStart = speedUnits * timeUnits
  sortEvents(events)

  var uniqueEvents = newSeq[BonfireEvent](0)
  for event in events:
    if uniqueEvents.len > 0 and uniqueEvents[uniqueEvents.len - 1].positionUnits == event.positionUnits:
      if event.weightedStart < uniqueEvents[uniqueEvents.len - 1].weightedStart:
        uniqueEvents[uniqueEvents.len - 1].weightedStart = event.weightedStart
    else:
      uniqueEvents.add event

  var copies = newSeq[EnvelopeCopy](uniqueEvents.len * 3)
  var copyIndex = 0
  for event in uniqueEvents:
    for shiftIndex in -1..1:
      copies[copyIndex].centerUnits = event.positionUnits + int64(shiftIndex) * periodUnits
      copies[copyIndex].weightedStart = event.weightedStart
      copyIndex += 1
  sortCopies(copies)
```

A later bonfire at the same longitude never helps, so only the earliest survives.

```nim
  let copyCount = copies.len
  var prefixMin = newSeq[int64](copyCount)
  var suffixMin = newSeq[int64](copyCount)
  var runningMin = int64(0)
  for index in 0..<copyCount:
    let candidate = copies[index].weightedStart - copies[index].centerUnits
    if index == 0 or candidate < runningMin: runningMin = candidate
    prefixMin[index] = runningMin
  runningMin = 0
  var reverseIndex = copyCount - 1
  while reverseIndex >= 0:
    let candidate = copies[reverseIndex].weightedStart + copies[reverseIndex].centerUnits
    if reverseIndex == copyCount - 1 or candidate < runningMin: runningMin = candidate
    suffixMin[reverseIndex] = runningMin
    reverseIndex -= 1
```

Each prefix term belongs to an increasing branch; each suffix term to a decreasing one.

**Peak and output.** Enumerate copy positions and crossings.

```nim
  var bestGrowth = int64(-1)
  var bestPositionTwice = int64(0)

  proc consider(candidateGrowth: int64, candidatePositionTwice: int64) =
    if candidateGrowth > bestGrowth or (candidateGrowth == bestGrowth and candidatePositionTwice < bestPositionTwice):
      bestGrowth = candidateGrowth
      bestPositionTwice = candidatePositionTwice

  for index in 0..<copyCount:
    let centerUnits = copies[index].centerUnits
    if centerUnits >= 0 and centerUnits < periodUnits:
      let leftLine = centerUnits + prefixMin[index]
      let rightLine = -centerUnits + suffixMin[index]
      consider(2 * min(leftLine, rightLine), 2 * centerUnits)

  for index in 0..<copyCount - 1:
    let crossingTwice = suffixMin[index + 1] - prefixMin[index]
    if crossingTwice < 0 or crossingTwice >= 2 * periodUnits: continue
    if crossingTwice < 2 * copies[index].centerUnits: continue
    if crossingTwice > 2 * copies[index + 1].centerUnits: continue
    consider(prefixMin[index] + suffixMin[index + 1], crossingTwice)

  var lastCopy = 0
  while lastCopy + 1 < copyCount and copies[lastCopy + 1].centerUnits <= 0: lastCopy += 1
  var firstCopy = copyCount - 1
  while firstCopy > 0 and copies[firstCopy - 1].centerUnits >= 0: firstCopy -= 1
  consider(2 * min(prefixMin[lastCopy], suffixMin[firstCopy]), 0)

  let timeMillis = (10 * bestGrowth + speedUnits) div (2 * speedUnits)
  var coordinateMillis = (bestPositionTwice + 10) div 20
  if coordinateMillis > 180000: coordinateMillis = coordinateMillis - 360000
  return formatMillis(timeMillis) & " " & formatMillis(coordinateMillis)
```

Positions are doubled until the final division, so ties stay exact. The last `consider` covers the zero meridian.

**Driver.** One input buffer and one output buffer.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'
var scanPos = 0
var outputBuffer = ""
while true:
  let speedUnits = nextScaled(inputData, scanPos)
  if speedUnits == sentinelSpeed: break
  let bonfireCount = nextInt(inputData, scanPos)
  appendOutput(outputBuffer, solveCase(speedUnits, bonfireCount, scanPos, inputData))
  outputBuffer.add '\n'
stdout.write outputBuffer
```

The `-1` line ends the loop. Blank lines between blocks are skipped by the scanner.

## Complexity

Each block is sorted once, then scanned a constant number of times.

| Phase | Time | Space |
|---|---|---|
| Read and scale | O(N) | N events |
| Sort events and copies | O(N log N) | N copies |
| Prefix and suffix minima | O(N) | 2N values |
| Peak scan | O(N) | constant |
| Output | one write per block | 256 KiB |

The two sorts dominate; the envelope scan is linear.

| Measure | Big O |
|---|---|
| Time | O(N log N) per block |
| Space | O(N) per block |

Checking every pair of bonfires costs O(N²) and still needs a sweep to find the peak. The envelope avoids that search.
