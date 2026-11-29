# CONDUIT — I Conduit (SPOJ)

<https://www.spoj.com/problems/CONDUIT/>

## Problem

Count the fewest straight segments needed to cover a set of line segments. Collinear pieces merge when they overlap or touch; crossing pieces stay separate.

Input holds sets. Each set starts with `segmentCount`, then four decimal coordinates per segment. A line containing `0` ends the input. Output one count per set.

| Item | Bound |
|---|---|
| Segments per set | at most 10 000 |
| Coordinates | 0 to 1001, at most two decimals |
| Segment length | non-zero |
| Judge limit | 1 s |

The segment count drives the sort; the coordinate range keeps arithmetic exact.

The sample case:

```
3
1.0 10.0 3.0 14.0
0.0 0.0 20.0 20.0
10.0 28.0 2.0 12.0
2
0.0 0.0 1.0 1.0
1.0 1.0 2.15 2.15
2
0.0 0.0 1.0 1.0
1.0 1.0 2.15 2.16
0
```

```
2
1
2
```

## Idea

Group segments by the infinite line they lie on, then merge each line's intervals. The answer is the number of merged intervals summed over all lines.

Think of sorting street addresses by street name. On each street, merge overlapping house-number ranges. Different streets never combine, even where they cross.

The program scales coordinates by 100 and stores each line as three exact integers. Sorting costs `O(n log n)` per set; checking every pair costs `O(n²)`. Takeaway: one sort and one sweep replace all pair checks.

## Why It Works

Four facts prove the count.

1. Multiplying by 100 turns every legal coordinate into an integer. The line coefficients stay exact, so no tolerance value is needed.
2. Dividing `(lineA, lineB, lineC)` by their gcd and fixing the sign gives one key per infinite line. Collinear segments share that key.
3. On a non-vertical line, x grows monotonically along the segment. Overlap in x therefore means overlap in space. Vertical lines use y instead.
4. Sorted intervals on one line merge with one sweep. A new interval starts a new drawn segment only when `lowCoord` exceeds `coveredUntil`.

The first sample set gives these values:

| Term | Meaning | Sample value |
|---|---|---|
| `lineA`, `lineB`, `lineC` | normalized line `2x − y + 800 = 0` | 2, -1, 800 |
| first interval | projection of `1.0 10.0 3.0 14.0` | [100, 300] |
| third interval | projection of `10.0 28.0 2.0 12.0` | [200, 1000] |
| `coveredUntil` | right end after merging | 1000 |
| `drawnCount` | drawn segments in the set | 2 |

The diagonal `0.0 0.0 20.0 20.0` lies on `x − y = 0`, a different key. It stays a separate drawn segment, so the answer is two.

In the second set, the two intervals meet at x = 100 and merge, giving one segment. In the third set, the second line has `y = x + 0.01`, so the answer returns to two.

## Code

**Types and integer scanner.** Exact scaled coordinates and segment records.

```nim
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

type ConduitSegment = object
  lineA: int64
  lineB: int64
  lineC: int64
  lowCoord: int64
  highCoord: int64

proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos += 1
  return value
```

`int64` holds cross products up to about 10¹⁰. `nextInt` reads set sizes and the sentinel.

```nim
proc nextScaledCoord(inputData: string, scanPos: var int): int64 =
  while scanPos < inputData.len and inputData[scanPos] <= ' ': scanPos += 1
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
  return int64(wholePart * 100 + fractionPart * scaleFactor)

proc appendOutput(outputBuffer: var string, text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Two fractional digits become hundredths. Output is appended to one buffer.

**Line key.** GCD normalization makes the key unique.

```nim
proc greatestCommonDivisor(firstValue: int64, secondValue: int64): int64 =
  var leftValue = firstValue
  var rightValue = secondValue
  if leftValue < 0: leftValue = -leftValue
  if rightValue < 0: rightValue = -rightValue
  while rightValue != 0:
    let remainder = leftValue mod rightValue
    leftValue = rightValue
    rightValue = remainder
  return leftValue

proc lessSegment(firstSegment, secondSegment: ConduitSegment): bool =
  if firstSegment.lineA != secondSegment.lineA: return firstSegment.lineA < secondSegment.lineA
  if firstSegment.lineB != secondSegment.lineB: return firstSegment.lineB < secondSegment.lineB
  if firstSegment.lineC != secondSegment.lineC: return firstSegment.lineC < secondSegment.lineC
  if firstSegment.lowCoord != secondSegment.lowCoord: return firstSegment.lowCoord < secondSegment.lowCoord
  return firstSegment.highCoord < secondSegment.highCoord
```

The comparator groups by line first, then by interval start.

```nim
proc mergeSegments(segments: var seq[ConduitSegment], buffer: var seq[ConduitSegment],
                   leftStart, middlePos, rightEnd: int) =
  var leftPos = leftStart
  var rightPos = middlePos
  var writePos = leftStart
  while leftPos < middlePos and rightPos < rightEnd:
    if lessSegment(segments[leftPos], segments[rightPos]):
      buffer[writePos] = segments[leftPos]
      leftPos += 1
    else:
      buffer[writePos] = segments[rightPos]
      rightPos += 1
    writePos += 1
  while leftPos < middlePos:
    buffer[writePos] = segments[leftPos]
    leftPos += 1
    writePos += 1
  while rightPos < rightEnd:
    buffer[writePos] = segments[rightPos]
    rightPos += 1
    writePos += 1

proc sortSegments(segments: var seq[ConduitSegment]) =
  if segments.len < 2: return
  var buffer = newSeq[ConduitSegment](segments.len)
  var blockSize = 1
  while blockSize < segments.len:
    var leftStart = 0
    while leftStart + blockSize < segments.len:
      let middlePos = leftStart + blockSize
      let rightEnd = min(leftStart + 2 * blockSize, segments.len)
      mergeSegments(segments, buffer, leftStart, middlePos, rightEnd)
      leftStart = leftStart + 2 * blockSize
    while leftStart < segments.len:
      buffer[leftStart] = segments[leftStart]
      leftStart += 1
    swap segments, buffer
    blockSize = blockSize * 2
```

Bottom-up merge sort uses one buffer and explicit comparisons. Both Nim compilers accept it.

**One sweep.** A changed line key or a gap starts a new segment.

```nim
  var drawnCount = 0
  var previousA = int64(0)
  var previousB = int64(0)
  var previousC = int64(0)
  var coveredUntil = int64(0)
  for segmentIndex in 0..<segmentCount:
    let currentSegment = segments[segmentIndex]
    let newLine = segmentIndex == 0 or currentSegment.lineA != previousA or
                  currentSegment.lineB != previousB or currentSegment.lineC != previousC
    if newLine:
      drawnCount += 1
      coveredUntil = currentSegment.highCoord
      previousA = currentSegment.lineA
      previousB = currentSegment.lineB
      previousC = currentSegment.lineC
    elif currentSegment.lowCoord > coveredUntil:
      drawnCount += 1
      coveredUntil = currentSegment.highCoord
    elif currentSegment.highCoord > coveredUntil:
      coveredUntil = currentSegment.highCoord
  return $drawnCount
```

Touching intervals merge because equality does not open a gap. The sweep is linear after sorting.

**Driver.** Read everything once, stop at the sentinel.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'
var scanPos = 0
var outputBuffer = ""
while true:
  let segmentCount = nextInt(inputData, scanPos)
  if segmentCount == 0: break
  appendOutput(outputBuffer, solveCase(segmentCount, scanPos, inputData))
  outputBuffer.add '\n'
stdout.write outputBuffer
```

Blank lines and spacing cannot desync the scanner. The final write flushes the tail.

## Complexity

Each set is sorted and swept independently.

| Phase | Time | Space |
|---|---|---|
| Read input | one pass over bytes | input bytes |
| Scale and normalize | O(n) | n records |
| Sort by line and start | O(n log n) | n records |
| Merge sweep | O(n) | constant |
| Output | one write per block | 256 KiB |

The sort dominates; the sweep only walks the sorted array once.

| Measure | Big O |
|---|---|
| Time | O(n log n) per set |
| Space | O(n) per set |

Checking all segment pairs costs O(n²) and still needs a separate grouping step. The sorted key removes that work.
