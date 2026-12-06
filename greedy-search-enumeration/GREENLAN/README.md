# GREENLAN — Greens Land (SPOJ)

<https://www.spoj.com/problems/GREENLAN/>

## Problem

A square field has field cells and lake cells. Count the rectangular fences whose edges touch no lake cell.

Input starts with the test count. Each case gives N, then N rows of N characters. A dot marks a field cell, and an X marks a lake. Output one count per case.

| item | bound |
|---|---|
| test cases | up to 100 |
| land size N | 1 to 300 |
| cell character | `.` or `X` |
| judge limit | 1000 ms, 1536 MB |

A lake inside a rectangle is allowed when no fence edge touches it. A lake diagonally outside a corner is also allowed.

Sample input:

```
4
3
...
.X.
...
3
X..
...
X..
6
......
......
......
......
......
......
5
.....
....X
.X...
.....
...XX
```

Sample output:

```
5
8
441
23
```

## Idea

A fence edge separates two neighbouring cells, so a lake spoils the edge only when the lake is one of those two cells. Picture the fence as four walls: each wall is safe when every cell pressed against it is a field.

Fix the top row `top` and the bottom row `bottom`. The top wall runs between rows `top - 1` and `top`, and the bottom wall runs between rows `bottom` and `bottom + 1`. A column can carry both walls only when the four cells in those rows are fields. Two bit masks hold this: one for the columns clear for the walls, and one for the vertical lines clear for the sides.

Sweep the columns from left to right. A blocked column closes the current run of clear columns. Inside a run, each clear left line adds one to a counter, and each clear right line adds that counter to the answer. The sweep costs one bit operation per machine word plus one step per blocked column, so a band is cheap.

Many lands repeat the same row pattern. When every lower row gives the same wall mask, the run layout never changes. The side lines only drop out as the bottom row grows. Removing one line lowers a run's pair count by the old count minus one. The answer updates in constant time.

A land with no lakes admits every rectangle, so its count is `(N(N+1)/2)²` and it skips the sweep. The naive way checks every border cell of every rectangle, which costs O(N⁵).

## Why It Works

1. A fence edge is shared by one cell inside the rectangle and one cell outside it.
2. The top edge sits between rows `top - 1` and `top`. A lake in either row at that column blocks it. The bottom edge follows the same rule with rows `bottom` and `bottom + 1`.
3. So four rows decide which columns can carry the top and bottom walls: `top - 1`, `top`, `bottom`, and `bottom + 1`.
4. The left edge between columns `left - 1` and `left` is blocked by a lake in either column anywhere in rows `top` to `bottom`. The right edge follows the same rule with columns `right` and `right + 1`.
5. A rectangle is valid exactly when its columns sit inside one clear run and both of its side lines are clear.
6. Every valid rectangle is a pair of clear side lines inside one run, so adding the pair counts over all runs counts every rectangle once.
7. When only the side lines change, a run loses one line. Its pair count falls by the old count minus one, so the total follows in constant time.
8. A land with no lakes admits every rectangle. Its count is `(N(N+1)/2)²`.

| term | meaning |
|---|---|
| `horizontal` | one bit per column: the column is clear for the top and bottom walls of the band |
| `columnMask` | one bit per vertical line: the line is clear for both side walls |
| `cleanColumns` | number of clear vertical lines |
| `runLines` | number of clear side lines inside one run |
| `runTotal` | pair count of clear side lines over all runs of the band |
| `stable` | every lower row gives the same `horizontal` mask |

For the 3×3 sample with one lake in the center, the bands give these counts. The columns are numbered 0 to 2, and the vertical lines 0 to 3.

| band top, bottom | clear columns | clear side lines | fences |
|---|---|---|---|
| 0, 0 | 0, 2 | 0, 1, 2, 3 | 2 |
| 0, 1 | 0, 2 | 0, 3 | 0 |
| 0, 2 | 0, 1, 2 | 0, 3 | 1 |
| 1, 1 | 0, 2 | 0, 3 | 0 |
| 1, 2 | 0, 2 | 0, 3 | 0 |
| 2, 2 | 0, 2 | 0, 1, 2, 3 | 2 |

The six band counts add up to 5, which matches the sample answer.

## Code

**Input reader.** One bulk read, then a hand scanner for integers and a row copier that skips line breaks.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, position: var int): int =
  while position < data.len and (data[position] < '0' or data[position] > '9'):
    inc position
  var value = 0
  while position < data.len and data[position] >= '0' and data[position] <= '9':
    value = value * 10 + int(data[position]) - 48
    inc position
  return value

proc readRow(data: string, position: var int, row: var string, base: int, width: int) =
  while position < data.len and data[position] <= ' ':
    inc position
  for column in 0 ..< width:
    row[base + column] = data[position + column]
  position += width
```

**Output and bit test.** Answers collect in one buffer and leave in large blocks. The inline bit test keeps the hot loop short.

```nim
proc isSet(mask: LineMask, index: int): bool {.inline.} =
  return ((mask[index shr 6] shr (index and 63)) and 1'u64) != 0'u64

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

**Wall masks.** `horizontalFree` marks clear columns for each horizontal line, and `verticalFree` marks clear lines for each row. Outside the field counts as a field.

```nim
  var horizontalFree = newSeq[LineMask](landSize + 1)
  for line in 0 .. landSize:
    for word in 0 ..< maskWordCount:
      horizontalFree[line][word] = 0'u64
    for column in 0 ..< landSize:
      let above = if line > 0: lakeCell[(line - 1) * landSize + column] else: 0'u8
      let below = if line < landSize: lakeCell[line * landSize + column] else: 0'u8
      if (above or below) == 0:
        horizontalFree[line][column shr 6] =
          horizontalFree[line][column shr 6] or (1'u64 shl (column and 63))
  var verticalFree = newSeq[LineMask](landSize)
  for row in 0 ..< landSize:
    for word in 0 ..< maskWordCount:
      verticalFree[row][word] = 0'u64
    for line in 0 .. landSize:
      let left = if line > 0: lakeCell[row * landSize + line - 1] else: 0'u8
      let right = if line < landSize: lakeCell[row * landSize + line] else: 0'u8
      if (left or right) == 0:
        verticalFree[row][line shr 6] =
          verticalFree[row][line shr 6] or (1'u64 shl (line and 63))
```

**Band count.** Blocked columns split the band into runs. Each run adds the number of clear line pairs it holds, and `runBase` carries the pair start across machine words.

```nim
proc countBand(horizontal: LineMask, vertical: LineMask, landSize: int): int64 =
  let lastColumn = landSize - 1
  let lastWord = lastColumn shr 6
  let tailBits = (lastColumn and 63) + 1
  var tailMask = not 0'u64
  if tailBits < 64:
    tailMask = (1'u64 shl tailBits) - 1'u64
  var countedBefore = 0
  var runBase = 0
  var total: int64 = 0
  for word in 0 .. lastWord:
    let rawVertical = vertical[word]
    let wordVertical = if word == lastWord: rawVertical and tailMask else: rawVertical
    let wordCount = int(countSetBits(wordVertical))
    var zeroBits = (not horizontal[word]) and
      (if word == lastWord: tailMask else: not 0'u64)
    while zeroBits != 0'u64:
      let bit = int(countTrailingZeroBits(zeroBits))
      var runCount = wordCount
      if bit < 63:
        runCount = int(countSetBits(wordVertical and ((1'u64 shl (bit + 1)) - 1'u64)))
      let lines = countedBefore + runCount - runBase
      total += int64(lines * (lines - 1)) div 2
      runBase = countedBefore + runCount
      zeroBits = zeroBits and (zeroBits - 1'u64)
    countedBefore += wordCount
  var closeLine = 0
  if isSet(vertical, landSize):
    closeLine = 1
  let lines = countedBefore + closeLine - runBase
  total += int64(lines * (lines - 1)) div 2
  return total
```

**Stable runs.** When all lower rows share the wall mask, the runs never change. The program builds them once and records the line count of every run.

```nim
    var runTotal: int64 = 0
    if stable:
      var runCount = 0
      var openRun = -1
      for column in 0 .. landSize:
        let columnFree = column < landSize and isSet(horizontal, column)
        if columnFree:
          if openRun < 0:
            runLines[runCount] = 0
            openRun = runCount
            inc runCount
          runId[column] = int16(openRun)
          if isSet(columnMask, column):
            inc runLines[openRun]
        else:
          if openRun < 0:
            runLines[runCount] = 0
            openRun = runCount
            inc runCount
          runId[column] = int16(openRun)
          if isSet(columnMask, column):
            inc runLines[openRun]
          openRun = -1
      for run in 0 ..< runCount:
        let lines = int(runLines[run])
        runTotal += int64(lines * (lines - 1)) div 2
```

**Band loop.** Each new bottom row removes side lines. A stable band updates only the line counts; any other band recounts with the pair formula.

```nim
    for bottom in top ..< landSize:
      let bandCount = if stable: runTotal else: countBand(horizontal, columnMask, landSize)
      total += bandCount
      if bottom == landSize - 1:
        break
      var lostMask: LineMask
      var lostColumns = 0
      for word in 0 ..< maskWordCount:
        lostMask[word] = columnMask[word] and (not verticalFree[bottom + 1][word]) and
          validMask[word]
        lostColumns += int(countSetBits(lostMask[word]))
        columnMask[word] = columnMask[word] and verticalFree[bottom + 1][word]
        if not stable:
          horizontal[word] = horizontalFree[top][word] and horizontalFree[bottom + 2][word]
      cleanColumns -= lostColumns
      if cleanColumns < 2:
        break
      if stable:
        for word in 0 ..< maskWordCount:
          var bits = lostMask[word]
          while bits != 0'u64:
            let column = word * 64 + int(countTrailingZeroBits(bits))
            let run = int(runId[column])
            runTotal -= int64(runLines[run]) - 1
            dec runLines[run]
            bits = bits and (bits - 1'u64)
```

## Complexity

Each case builds two mask tables, then sweeps every row band. The sweep reads whole machine words, so a band needs about N/64 word steps plus one step per blocked column.

| phase | time | space |
|---|---|---|
| input read | O(N²) characters | one input string |
| wall masks | O(N²) cells | O(N²) bytes plus O(N) words |
| stable check | O(N²/64) word steps per top row | O(1) |
| band count | O(N/64) word steps plus blocked columns | O(N) masks |
| stable bands | O(1) per band plus one step per lost line | O(N) run arrays |
| output | one buffered block per case | block buffer |

| measure | Big O |
|---|---|
| time per case, worst | O(N³) |
| time per case, all land | O(N²) |
| space per case | O(N²) |

Checking every border cell of every rectangle would cost O(N⁵), while the band sweep needs no border rescan.
