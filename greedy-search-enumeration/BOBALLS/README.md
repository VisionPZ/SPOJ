# BOBALLS — Bouncing Balls (SPOJ)

<https://www.spoj.com/problems/BOBALLS/>

## Problem

Two balls fall through a grid of digits and platforms, and the player picks their starting columns. Each ball scores the digits on its path, but a digit crossed by both balls scores once, so the goal is the largest expected combined score.

The first input line holds the test count. Each test starts with `N` and `M`, followed by `N` rows of `M` characters. A character is a digit from 0 to 9 or `P` for a platform. Print the maximum expected score with four digits after the decimal point.

The bounds from the statement:

| item | bound |
|---|---|
| tests | 1 to 100 |
| rows N and columns M | 3 to 100 |
| cell symbols | digits 0 to 9 or P |
| judge limit | 1000 ms |

Platforms never touch a grid boundary, no two platforms are diagonal neighbors, and a ball never rebounds along a row.

Sample input:

```
4
5 5
53214
53214
53214
54214
53214
5 5
00000
0P0P0
00000
01P20
00000
5 5
09090
0P0P0
00000
01P20
00000
6 6
112214
211243
30PPP2
423378
1P9753
220102
```

Sample output:

```
45.0000
2.2500
19.3125
35.5000
```

## Idea

Think of the two balls as raindrops on a tiled roof: each tile pays once even when both drops cross it. The trick is to compute each ball's chance of visiting every cell, then subtract the chance that both visit it.

The program moves all starting columns at once. For each row it keeps one probability per (column, start) pair. A platform run of length L turns every crossing ball into one shared sum, so the whole run costs one vector sum instead of L separate walks. The visits then feed a double-row loop that adds the shared-score matrix two start rows at a time.

Building the matrix costs one multiply per start pair per visited cell. Enumerating complete random paths would cost an exponential number of paths. A direct per-start walk is correct but writes the cell table one start at a time, which is slower than the shared run sums and the blocked pair loop.

All probabilities are sums of powers of one half, so the final score is exact in binary floating point before rounding.

## Why It Works

1. A ball drops straight down while the cell below has no platform.
2. When the cell below is a platform, the ball rolls left or right with equal chance and keeps that direction across the run.
3. Every ball inside a platform run reaches the run's two exits, so the sum over a run is shared by all its cells.
4. For a cell inside a run, the visit chance is half of its own chance plus half of the run sum.
5. The two balls move independently, so the chance both reach a cell is the product of their two cell probabilities.
6. Expected union score equals the sum of both single scores minus the expected double count at every cell.
7. Rounding the best score to four decimals gives the printed answer.

The main terms and formulas:

| term | meaning |
|---|---|
| `visits` | chance that a start column visits a cell |
| `singleExpected` | expected score of one ball for one start |
| `overlap` | expected score counted twice by the two balls |
| `runSum` | sum of current probabilities across one platform run |

The table names the arrays that drive the pass and the pair scan.

The gen.py oracle enumerates complete paths with exact fractions. On a platform-free 3 by 3 grid it produces this trace:

```
column sums: 1+4+7 = 12, 2+5+8 = 15, 3+6+9 = 18
best pair uses columns 1 and 2 -> 15 + 18 = 33
overlap is zero because the columns differ -> 33.0000
```

The trace shows why the shared starting row costs nothing when the columns differ.

## Code

**Input and scanner.** One read loads the tests, and fields keep digit strings intact.

```nim
const flushBlockBytes = 1 shl 17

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

proc nextField(data: string, pos: var int): string =
  while pos < data.len and (data[pos] == ' ' or data[pos] == '\n' or data[pos] == '\r' or data[pos] == '\t'):
    pos += 1
  var field = ""
  while pos < data.len and data[pos] != ' ' and data[pos] != '\n' and data[pos] != '\r' and data[pos] != '\t':
    field.add data[pos]
    pos += 1
  return field

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Grid rows are read as whole fields.
Platform cells store a zero score.
The scanner ignores line breaks between rows.

**Probability pass.** Each row updates all starts, and each platform run is one shared sum.

```nim
  var currentProb = newSeq[float](columnCount * columnCount)
  var nextProb = newSeq[float](columnCount * columnCount)
  var visits = newSeq[float](columnCount * columnCount)
  var singleExpected = newSeq[float](columnCount)
  var overlap = newSeq[float](columnCount * columnCount)
  var runSum = newSeq[float](columnCount)
  for startColumn in 0 .. columnCount - 1:
    currentProb[startColumn * columnCount + startColumn] = 1.0
  for rowIndex in 0 .. rowCount - 1:
    for indexValue in 0 .. columnCount * columnCount - 1:
      nextProb[indexValue] = 0.0
      visits[indexValue] = 0.0
    let rowBase = rowIndex * columnCount
    for columnIndex in 0 .. columnCount - 1:
      let offset = columnIndex * columnCount
      if rowIndex < rowCount - 1 and grid[rowIndex + 1][columnIndex] == 'P':
        continue
      for startColumn in 0 .. columnCount - 1:
        let probability = currentProb[offset + startColumn]
        if probability != 0.0:
          visits[offset + startColumn] = probability
          if rowIndex < rowCount - 1:
            nextProb[offset + startColumn] = nextProb[offset + startColumn] + probability
```

A clear cell below sends the ball straight down.
The stay case copies the probability into both the visit row and the next row.

**Platform runs.** One run sum serves every cell of the run, and both exits receive half of it.

```nim
    if rowIndex < rowCount - 1:
      let platformRow = grid[rowIndex + 1]
      var columnIndex = 1
      while columnIndex < columnCount - 1:
        if platformRow[columnIndex] != 'P':
          columnIndex += 1
          continue
        let runStart = columnIndex
        while columnIndex < columnCount - 1 and platformRow[columnIndex] == 'P':
          columnIndex += 1
        let runEnd = columnIndex - 1
        let leftExit = runStart - 1
        let rightExit = runEnd + 1
        for startColumn in 0 .. columnCount - 1:
          runSum[startColumn] = 0.0
        for runColumn in runStart .. runEnd:
          let offset = runColumn * columnCount
          for startColumn in 0 .. columnCount - 1:
            runSum[startColumn] = runSum[startColumn] + currentProb[offset + startColumn]
        let half = 0.5
        for runColumn in runStart .. runEnd:
          let offset = runColumn * columnCount
          for startColumn in 0 .. columnCount - 1:
            let probability = currentProb[offset + startColumn]
            if probability != 0.0 or runSum[startColumn] != 0.0:
              visits[offset + startColumn] = visits[offset + startColumn] + half * (probability + runSum[startColumn])
        for startColumn in 0 .. columnCount - 1:
          let halfSum = half * runSum[startColumn]
          if halfSum != 0.0:
            visits[leftExit * columnCount + startColumn] = visits[leftExit * columnCount + startColumn] + halfSum
            visits[rightExit * columnCount + startColumn] = visits[rightExit * columnCount + startColumn] + halfSum
            nextProb[leftExit * columnCount + startColumn] = nextProb[leftExit * columnCount + startColumn] + halfSum
            nextProb[rightExit * columnCount + startColumn] = nextProb[rightExit * columnCount + startColumn] + halfSum
```

The run sum is built once per run.
The visit chance is half of own plus half of run sum.
Both exits take half of the run sum into the next row.

**Pair scan and output.** Visits are added to the overlap matrix two starts at a time, then the best pair is rounded.

```nim
    for cellIndex in 0 .. columnCount - 1:
      let cellValue = float(cellValues[rowBase + cellIndex])
      if cellValue == 0.0:
        continue
      let offset = cellIndex * columnCount
      var lowActive = 0
      while lowActive < columnCount and visits[offset + lowActive] == 0.0:
        lowActive += 1
      if lowActive == columnCount:
        continue
      var highActive = columnCount - 1
      while visits[offset + highActive] == 0.0:
        highActive -= 1
      var firstColumn = lowActive
      while firstColumn + 1 <= highActive:
        let firstWeight = visits[offset + firstColumn]
        let secondWeight = visits[offset + firstColumn + 1]
        if firstWeight != 0.0:
          singleExpected[firstColumn] = singleExpected[firstColumn] + cellValue * firstWeight
        if secondWeight != 0.0:
          singleExpected[firstColumn + 1] = singleExpected[firstColumn + 1] + cellValue * secondWeight
        let scaledFirst = firstWeight * cellValue
        let scaledSecond = secondWeight * cellValue
        let firstBase = firstColumn * columnCount
        let secondBase = firstBase + columnCount
        let diagonalSlot = firstBase + firstColumn
        overlap[diagonalSlot] = overlap[diagonalSlot] + scaledFirst * firstWeight
        for secondColumn in firstColumn + 1 .. highActive:
          let sourceValue = visits[offset + secondColumn]
          let firstSlot = firstBase + secondColumn
          overlap[firstSlot] = overlap[firstSlot] + scaledFirst * sourceValue
          let secondSlot = secondBase + secondColumn
          overlap[secondSlot] = overlap[secondSlot] + scaledSecond * sourceValue
        firstColumn += 2
```

Only active start columns are touched.
Two rows share each load of the source vector.
Zero-value cells skip the pair loop.

**Final score.** The best pair is read from the single sums minus the shared part.

```nim
  var bestExpected = 0.0
  for firstColumn in 0 .. columnCount - 1:
    for secondColumn in firstColumn .. columnCount - 1:
      let candidate = singleExpected[firstColumn] + singleExpected[secondColumn] - overlap[firstColumn * columnCount + secondColumn]
      if candidate > bestExpected:
        bestExpected = candidate
  let scaledScore = int(bestExpected * 10000.0 + 0.5)
  let wholePart = scaledScore div 10000
  let fractionPart = scaledScore mod 10000
  var fractionText = $(fractionPart)
  while fractionText.len < 4:
    fractionText = "0" & fractionText
  appendOutput($(wholePart) & "." & fractionText)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

Only upper-triangle pairs are scanned.
Adding one half before truncation rounds to four decimals.
The last write flushes the remaining block.

## Complexity

The probability pass touches every cell for every start once per row, and the pair scan visits each cell once for every active start pair.

| phase | time | space |
|---|---|---|
| input read | one pass over grid rows | grid strings |
| probability pass | N rows times M columns times M starts | M squared values per row |
| run sums | N rows times P cells times M starts | M values per run |
| pair scan | N times M cells times A squared pairs | M squared overlaps |
| output | one line per test | block buffer |

Here A is the number of active start columns at a cell, at most M.

The overall asymptotic bounds:

| measure | Big O |
|---|---|
| time | O(N times M cubed) |
| space | O(N times M squared) |

Enumerating all random path pairs for all starts would grow exponentially in the row count.

The cell-probability table turns that exponential work into one bounded pair scan.
