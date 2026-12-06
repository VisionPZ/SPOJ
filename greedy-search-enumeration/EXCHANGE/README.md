# EXCHANGE — Exchange (SPOJ)

<https://www.spoj.com/problems/EXCHANGE/>

## Problem

Start with some Rpin cash and trade over n days. On any day you can convert cash into Mone and Luck. You can also convert them back at that day's prices. Find the largest cash amount after day n.

The first line gives the number of cases, at most five. Each case starts with n and the starting cash S. Then n lines give a, b, and Rate for one day each. Print one real number with three decimals per case.

| item | bound |
|---|---|
| cases | at most 5 |
| days n | 1 to 100000 |
| a and b | 0 to 10 |
| Rate | 0 to 100 |
| answer | below 1000000000 |
| judge limit | 1000 ms |

The number of days drives the design, since each day adds one decision.

Sample input:

```
1
3 100
1 1 1
1 2 2
2 2 3
```

Sample output:

```
225.000
```

## Idea

A buy and a later sell are like money passing through a tunnel. The entry fee comes from the buy day. The exit price comes from the sell day.

The algorithm keeps the best cash after each day. Each earlier day adds one line to a collection. The line is y equals slope times x plus intercept. The current day asks for the highest line at x equals a divided by b. A Li Chao tree answers that query in logarithmic time. Checking every buy sell pair takes quadratic time and exceeds the day bound.

Each day adds one line and asks one question.

## Why It Works

1. Spending R Rpin on day j yields two amounts. M equals R times Rate divided by a times Rate plus b. L equals R divided by a times Rate plus b.
2. Selling on day i returns an expression in R and the two rates. The numerator is Rate sub j times a sub i plus b sub i. The denominator is a sub j times Rate sub j plus b sub j.
3. Set slope sub j to capital times Rate over that denominator, and intercept sub j to capital over that denominator.
4. The return is slope sub j times a sub i plus intercept sub j times b sub i. This is a dot product of a stored pair and a query pair.
5. With x equals a over b, each stored pair becomes a line, and a Li Chao tree returns the best value at every query point.

| term | meaning |
|---|---|
| `dayRates` | Mone rate, Luck rate, and Mone to Luck ratio on each day |
| `coordinates` | sorted query coordinates a divided by b |
| `bestCapital` | best cash held after the current day |
| `highestSlope` | largest stored slope, used when b equals zero |
| `hullTree` | Li Chao tree of return lines |
| `radixSource` | radix sort buffers for the coordinates |

The table shows that each day adds one line and one query.

A trace for the sample case:

```
day  a  b  Rate  capital after day
1    1  1  1     100
2    1  2  2     150
3    2  2  3     225
```

The trace matches the sample output and uses two buy sell pairs.

## Code

**Program setup and input parsing.** The program reads the whole stream in 1 MiB blocks and parses every number with a hand scanner.

```nim
const flushBlockBytes = 1 shl 17
const missingValue = -1e100
const radixBits = 16
const radixSize = 1 shl radixBits
const radixMask = radixSize - 1

type DayRate = object
  moneRate: float
  luckRate: float
  shareRate: float

var inputData = ""
var inputChunk = newString(1 shl 20)
while true:
  let bytesRead = stdin.readBuffer(addr inputChunk[0], inputChunk.len)
  if bytesRead <= 0:
    break
  let oldLength = inputData.len
  inputData.setLen(oldLength + bytesRead)
  copyMem(addr inputData[oldLength], addr inputChunk[0], bytesRead)

var scanPos = 0

proc nextInt(data: string, pos: var int): int {.inline.} =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc nextReal(data: string, pos: var int): float {.inline.} =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-' and data[pos] != '.':
    pos += 1
  var sign = 1.0
  if data[pos] == '-':
    sign = -1.0
    pos += 1
  var value = 0.0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10.0 + float(int(data[pos]) - 48)
    pos += 1
  if pos < data.len and data[pos] == '.':
    pos += 1
    var scale = 0.1
    while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
      value += float(int(data[pos]) - 48) * scale
      scale *= 0.1
      pos += 1
  if pos < data.len and (data[pos] == 'e' or data[pos] == 'E'):
    pos += 1
    var exponentSign = 1
    if data[pos] == '-':
      exponentSign = -1
      pos += 1
    elif data[pos] == '+':
      pos += 1
    var exponent = 0
    while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
      exponent = exponent * 10 + int(data[pos]) - 48
      pos += 1
    var factor = 1.0
    for step in 1 .. exponent:
      factor *= 10.0
    if exponentSign < 0:
      value = value / factor
    else:
      value = value * factor
  return sign * value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The scanner reads a sign, digits, a decimal point, and an exponent.
All answers pass through one block buffer.

**Coordinate sort and hull.** Coordinates are sorted as 64-bit float keys, deduplicated, and stored in a Li Chao tree.

```nim
var radixSource: seq[uint64] = @[]
var radixTarget: seq[uint64] = @[]
var bucketCounts = newSeq[int](radixSize)

proc sortCoordinates(values: var seq[float]) =
  let count = values.len
  if radixSource.len < count:
    radixSource.setLen(count)
    radixTarget.setLen(count)
  for i in 0 ..< count:
    radixSource[i] = cast[uint64](values[i])
  var source = radixSource
  var target = radixTarget
  var shift = 0
  while shift < 64:
    for i in 0 ..< radixSize:
      bucketCounts[i] = 0
    for i in 0 ..< count:
      bucketCounts[int((source[i] shr uint64(shift)) and uint64(radixMask))] += 1
    var total = 0
    for i in 0 ..< radixSize:
      let oldCount = bucketCounts[i]
      bucketCounts[i] = total
      total += oldCount
    for i in 0 ..< count:
      let bucket = int((source[i] shr uint64(shift)) and uint64(radixMask))
      target[bucketCounts[bucket]] = source[i]
      bucketCounts[bucket] += 1
    swap(source, target)
    shift += radixBits
  for i in 0 ..< count:
    values[i] = cast[float](source[i])

type HullLine = object
  slope: float
  intercept: float

proc insertHullLine(tree: var seq[HullLine], coordinates: seq[float],
                    incomingLine: HullLine) =
  var newLine = incomingLine
  var nodeIndex = 1
  var leftIndex = 0
  var rightIndex = coordinates.len - 1
  while true:
    let middleIndex = (leftIndex + rightIndex) div 2
    let middleValue = coordinates[middleIndex]
    if newLine.slope * middleValue + newLine.intercept >
       tree[nodeIndex].slope * middleValue + tree[nodeIndex].intercept:
      swap tree[nodeIndex], newLine
    if leftIndex == rightIndex:
      return
    if newLine.slope == tree[nodeIndex].slope:
      return
    if newLine.slope > tree[nodeIndex].slope:
      nodeIndex = nodeIndex * 2 + 1
      leftIndex = middleIndex + 1
    else:
      nodeIndex = nodeIndex * 2
      rightIndex = middleIndex

proc queryHull(tree: seq[HullLine], coordinates: seq[float],
               targetCoordinate: float, targetIndex: int): float =
  var bestValue = 0.0
  var nodeIndex = 1
  var leftIndex = 0
  var rightIndex = coordinates.len - 1
  while true:
    let value = tree[nodeIndex].slope * targetCoordinate + tree[nodeIndex].intercept
    if value > bestValue:
      bestValue = value
    if leftIndex == rightIndex:
      return bestValue
    let middleIndex = (leftIndex + rightIndex) div 2
    if targetIndex <= middleIndex:
      nodeIndex = nodeIndex * 2
      rightIndex = middleIndex
    else:
      nodeIndex = nodeIndex * 2 + 1
      leftIndex = middleIndex + 1

proc findCoordinate(coordinates: seq[float], target: float): int =
  var lowIndex = 0
  var highIndex = coordinates.len - 1
  while lowIndex <= highIndex:
    let middleIndex = (lowIndex + highIndex) div 2
    if coordinates[middleIndex] == target:
      return middleIndex
    if coordinates[middleIndex] < target:
      lowIndex = middleIndex + 1
    else:
      highIndex = middleIndex - 1
  return 0
```

Four 16-bit radix passes sort the coordinates without comparisons.
Insertion keeps the line with the larger value at the middle coordinate.
A line with a larger slope can only win to the right, so it moves into the right child.
Queries walk one root-to-leaf path and take the maximum.

**Day sweep.** Each day queries once, then adds its own line.

```nim
var dayRates: seq[DayRate] = @[]
var coordinates: seq[float] = @[]
var hullTree: seq[HullLine] = @[]

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 ..< caseCount:
  let dayCount = nextInt(inputData, scanPos)
  let startingCapital = nextReal(inputData, scanPos)
  dayRates.setLen(dayCount)
  coordinates.setLen(dayCount)
  for dayIndex in 0 ..< dayCount:
    let moneRate = nextReal(inputData, scanPos)
    let luckRate = nextReal(inputData, scanPos)
    let shareRate = nextReal(inputData, scanPos)
    dayRates[dayIndex] = DayRate(moneRate: moneRate, luckRate: luckRate, shareRate: shareRate)
    if luckRate > 0.0:
      coordinates[dayIndex] = moneRate / luckRate
    else:
      coordinates[dayIndex] = 1e100
  sortCoordinates(coordinates)
  var uniqueCount = 0
  for i in 0 ..< dayCount:
    if uniqueCount == 0 or coordinates[i] != coordinates[uniqueCount - 1]:
      coordinates[uniqueCount] = coordinates[i]
      uniqueCount += 1
  coordinates.setLen(uniqueCount)
  let treeSize = uniqueCount * 4 + 4
  if hullTree.len < treeSize:
    hullTree.setLen(treeSize)
  for nodeIndex in 0 ..< treeSize:
    hullTree[nodeIndex] = HullLine(slope: 0.0, intercept: 0.0)
  var bestCapital = startingCapital
  var highestSlope = missingValue
  for dayIndex in 0 ..< dayCount:
    let moneRate = dayRates[dayIndex].moneRate
    let luckRate = dayRates[dayIndex].luckRate
    let shareRate = dayRates[dayIndex].shareRate
    var candidateCapital = bestCapital
    if luckRate > 0.0:
      let targetCoordinate = moneRate / luckRate
      let coordinateIndex = findCoordinate(coordinates, targetCoordinate)
      let hullValue = queryHull(hullTree, coordinates, targetCoordinate, coordinateIndex)
      let soldCapital = hullValue * luckRate
      if soldCapital > candidateCapital:
        candidateCapital = soldCapital
    elif moneRate > 0.0:
      let soldCapital = highestSlope * moneRate
      if soldCapital > candidateCapital:
        candidateCapital = soldCapital
    bestCapital = candidateCapital
    let exchangeValue = moneRate * shareRate + luckRate
    if exchangeValue > 0.0 and bestCapital > 0.0:
      let newSlope = bestCapital * shareRate / exchangeValue
      let newIntercept = bestCapital / exchangeValue
      let newLine = HullLine(slope: newSlope, intercept: newIntercept)
      insertHullLine(hullTree, coordinates, newLine)
      if newSlope > highestSlope:
        highestSlope = newSlope
  appendOutput(formatFloat(bestCapital, ffDecimal, 3))
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

Coordinates are sorted and made unique before the tree is built.
A zero b value reduces the query to the largest stored slope.
The answer is the cash held after the final day.

## Complexity

The sweep performs one insertion and one query for every day.

| phase | time | space |
|---|---|---|
| input read | one pass over the byte stream | one input buffer |
| parse | one scanner pass per token | no token copies |
| coordinate setup | four radix passes over n keys | two arrays of n keys |
| day sweep | one log n update per day | hull of four n slots |
| output | one line per case | block buffer |

The phase table shows that sorting and the sweep both scale with n.

| measure | Big O |
|---|---|
| time | O(n log n) per case |
| space | O(n) per case |

Trying all buy sell pairs costs quadratic time, while the hull costs logarithmic time per day.
