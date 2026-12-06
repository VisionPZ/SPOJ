# CAKE2 — Cake (SPOJ)

<https://www.spoj.com/problems/CAKE2/>

## Problem

Draw N distinct infinite lines on a plane and report how many regions they create. Each line is given by two integer points with coordinates up to 10000 in absolute value.

| item | bound |
|---|---|
| lines N | at most 3000 |
| each coordinate | absolute value at most 10000 |
| duplicate lines | none |
| judge limit | 1500 ms, 1536 MB |

A new line adds one region plus one more region for each distinct point where it crosses an earlier line.

Sample input:

```
4
5 0 0 5
4 0 4 5
2 4 3 4
1 1 1 5
```

Sample output:

```
9
```

## Idea

Count crossings as you lay down each line, like slicing a loaf and counting the new faces exposed by each cut. Each crossing with an earlier line gives a parameter along the current line as an exact integer ratio `numerator / denominator`. Both integers fit in 32 bits and are exact in IEEE-754 double precision, so equal ratios always produce the exact same double key. Sorting by that double key groups concurrent crossings together, and exact 64-bit cross-multiplication breaks any ties within a run. Each line then adds its distinct crossing count plus one.

## Why It Works

1. A line with no crossings splits one existing region into two.
2. Each distinct crossing point on a new line splits one more region.
3. Parallel lines share no crossing point and are skipped when `denominatorValue` is zero.
4. Numerators and denominators stay within 8 × 10^8, well below 2^53, so equal fractions always round to the same `float64` quotient.
5. Inside each run of equal `float64` keys, exact `int64` cross-multiplication separates any distinct fractions that rounded to the same double.
6. Summing the distinct counts over all lines gives the total region count.

The names below match the source identifiers.

| term | meaning |
|---|---|
| `lineA`, `lineB`, `lineC` | coefficients of the implicit line equation |
| `denominatorValue` | zero exactly when two lines are parallel |
| `crossings` | reusable array of `(key, numerator, denominator)` records |
| `distinctPoints` | number of unique crossings for the current line |

Avoiding per-pair GCD calls removes millions of integer divisions while keeping concurrency detection exact.

The line-by-line totals for the sample, produced by the oracle in gen.py:

| line | distinct crossings | regions added | running total |
|---|---|---|---|
| 1 | 0 | 1 | 2 |
| 2 | 1 | 2 | 4 |
| 3 | 2 | 3 | 7 |
| 4 | 1 | 2 | 9 |

Lines 1, 3, and 4 meet at one point, counted once for the line added last.

## Code

**Input and sorting helper.** The reader loads stdin in bulk and sorts crossing keys in place.

```nim
const firstDigitValue = 48
const maxLines = 3005

type Crossing = object
  key: float64
  numerator: int32
  denominator: int32

var inputData = ""
var readChunk = newString(1 shl 17)
while true:
  let got = readBuffer(stdin, addr readChunk[0], readChunk.len)
  if got <= 0:
    break
  let oldLen = inputData.len
  inputData.setLen(oldLen + got)
  copyMem(addr inputData[oldLen], addr readChunk[0], got)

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

var crossings: array[0 .. maxLines, Crossing]

proc sortCrossings(leftBound, rightBound: int) =
  var stackL: array[0 .. 63, int]
  var stackR: array[0 .. 63, int]
  var top = 0
  stackL[0] = leftBound
  stackR[0] = rightBound
  while top >= 0:
    let lo = stackL[top]
    let hi = stackR[top]
    top -= 1
    if hi - lo <= 16:
      for i in lo + 1 .. hi:
        let cur = crossings[i]
        var j = i - 1
        while j >= lo and crossings[j].key > cur.key:
          crossings[j + 1] = crossings[j]
          j -= 1
        crossings[j + 1] = cur
      continue
    let mid = (lo + hi) shr 1
    if crossings[mid].key < crossings[lo].key:
      swap(crossings[mid], crossings[lo])
    if crossings[hi].key < crossings[lo].key:
      swap(crossings[hi], crossings[lo])
    if crossings[mid].key < crossings[hi].key:
      swap(crossings[mid], crossings[hi])
    let pivot = crossings[hi].key
    var i = lo
    var j = hi
    while true:
      while crossings[i].key < pivot:
        i += 1
      j -= 1
      while j > lo and crossings[j].key > pivot:
        j -= 1
      if i >= j:
        break
      swap(crossings[i], crossings[j])
      i += 1
    swap(crossings[i], crossings[hi])
    if i - 1 - lo > hi - (i + 1):
      if lo < i - 1:
        top += 1
        stackL[top] = lo
        stackR[top] = i - 1
      if i + 1 < hi:
        top += 1
        stackL[top] = i + 1
        stackR[top] = hi
    else:
      if i + 1 < hi:
        top += 1
        stackL[top] = i + 1
        stackR[top] = hi
      if lo < i - 1:
        top += 1
        stackL[top] = lo
        stackR[top] = i - 1
```

The scanner accepts negative coordinates.
The iterative Hoare quicksort sorts 16-byte crossing records without heap allocations.

**Line coefficient setup and region accumulation.** Each line computes its crossings with earlier lines, sorts by key, and deduplicates ties exactly.

```nim
var lineA: array[0 .. maxLines, int32]
var lineB: array[0 .. maxLines, int32]
var lineC: array[0 .. maxLines, int32]
var lineDirX: array[0 .. maxLines, int32]
var lineDirY: array[0 .. maxLines, int32]
var lineX1: array[0 .. maxLines, int32]
var lineY1: array[0 .. maxLines, int32]

let lineCount = nextInt(inputData, scanPos)
for lineIndex in 0 ..< lineCount:
  let firstX = int32(nextInt(inputData, scanPos))
  let firstY = int32(nextInt(inputData, scanPos))
  let secondX = int32(nextInt(inputData, scanPos))
  let secondY = int32(nextInt(inputData, scanPos))
  let directionX = secondX - firstX
  let directionY = secondY - firstY
  lineDirX[lineIndex] = directionX
  lineDirY[lineIndex] = directionY
  lineX1[lineIndex] = firstX
  lineY1[lineIndex] = firstY
  lineA[lineIndex] = directionY
  lineB[lineIndex] = -directionX
  lineC[lineIndex] = directionX * firstY - directionY * firstX

var regionCount: int64 = 1
for lineIndex in 0 ..< lineCount:
  var parameterCount = 0
  let curDirX = lineDirX[lineIndex]
  let curDirY = lineDirY[lineIndex]
  let curX1 = lineX1[lineIndex]
  let curY1 = lineY1[lineIndex]
  for previousLine in 0 ..< lineIndex:
    let denominatorValue = lineA[previousLine] * curDirX + lineB[previousLine] * curDirY
    if denominatorValue == 0:
      continue
    let numeratorValue = -(lineA[previousLine] * curX1 + lineB[previousLine] * curY1 + lineC[previousLine])
    crossings[parameterCount].key = float64(numeratorValue) / float64(denominatorValue)
    crossings[parameterCount].numerator = numeratorValue
    crossings[parameterCount].denominator = denominatorValue
    parameterCount += 1
  if parameterCount > 1:
    sortCrossings(0, parameterCount - 1)
  var distinctPoints = 0
  var scanIndex = 0
  while scanIndex < parameterCount:
    var runEnd = scanIndex
    let keyVal = crossings[scanIndex].key
    while runEnd + 1 < parameterCount and crossings[runEnd + 1].key == keyVal:
      runEnd += 1
    if runEnd == scanIndex:
      distinctPoints += 1
    else:
      var uniqueCount = 0
      for idx in scanIndex .. runEnd:
        var seen = false
        let numI = int64(crossings[idx].numerator)
        let denI = int64(crossings[idx].denominator)
        for prev in scanIndex ..< scanIndex + uniqueCount:
          if numI * int64(crossings[prev].denominator) == int64(crossings[prev].numerator) * denI:
            seen = true
            break
        if not seen:
          crossings[scanIndex + uniqueCount] = crossings[idx]
          uniqueCount += 1
      distinctPoints += uniqueCount
    scanIndex = runEnd + 1
  regionCount = regionCount + int64(distinctPoints + 1)

var outputBuffer = $regionCount & "\n"
stdout.write outputBuffer
```

A zero denominator marks a parallel pair.
Sorting groups equal keys, and 64-bit cross-multiplication verifies equality inside each tie run.

## Complexity

Let N be the number of lines.

| phase | time | space |
|---|---|---|
| coefficient setup | one equation per line | four arrays of N values |
| crossing scan | one fraction per line pair | one list of at most N fractions |
| sorting | sort each line's fractions | the same list |
| output | one append | one block buffer |

Each of the N lines sorts at most N fractions, so the total stays quadratic up to a logarithm.

| measure | Big O |
|---|---|
| time | O(N^2 log N) |
| space | O(N) |

Storing every intersection globally would need O(N^2) memory, while processing one line at a time uses O(N).
