# MONKK — Monkey King (SPOJ)

<https://www.spoj.com/problems/MONKK/>

## Problem

A grid cell holds a banana tree, an empty space, or a tax area. Choose one square block of cells and report the largest possible net banana gain.

The first line gives the test count T. Each case gives row count r and column count c, followed by r strings of length c. Print "Case k: answer" for each case.

| item | bound |
|---|---|
| test count T | up to 213 |
| rows r and columns c | 0 to 100 |
| cell symbols | B, ., T |
| judge limit | 1000 ms, 1536 MB |

A B contributes one banana and a T costs one; a dot contributes nothing. A grid with no profitable square reports zero.

Sample input:

```
2

3 3
BBB
BBB
BBB

5 5
T.BBB
TBBBB
.BBBB
TBBBB
.BBBB
```

Sample output:

```
Case 1: 9
Case 2: 16
```

## Idea

Treat each square as a rectangle whose sum can be read from four corners, like finding the weight of a crate from four scale readings. A cumulative table stores sums from the top-left corner to every cell, so each candidate square costs four lookups.

The algorithm builds the table, then tests square sides from the largest down. Testing squares costs O(r * c * min(r, c)). The scan stops once side² is no larger than the best total found, because a square of side s holds at most s² bananas. Testing every square in increasing size order throws that shortcut away; recomputing each square cell by cell multiplies the cost again.

The result is printed with the case number, one line per case.

## Why It Works

1. Assign 1 to B, -1 to T, and 0 to a dot.
2. The table entry for a row and column holds the sum of the rectangle from the top-left corner down to that cell, with one extra zero row and column.
3. Four table entries give the sum inside any rectangle in constant time.
4. Every square is fixed by its top row, left column, and side length, so enumerating them covers all choices.
5. A square of side s contains s² cells, each worth at most one, so its sum is at most s². Once s² is no larger than the best total, no smaller side can beat it.

| term | meaning |
|---|---|
| `buildTable` | fills the cumulative table from the scanned grid symbols |
| `cumulative` | summed-area table with one extra zero top row and left column |
| `stride` | table width, equal to c + 1 |
| `bestSquare` | scans sides from largest to smallest and returns the best total |
| `squareTotal` | net bananas in one candidate square |
| `bestRow` | largest square total for the current side |
| `bestTotal` | largest square total seen so far |
| `nextCell` | reader that skips whitespace and returns one grid symbol |

The running row sum fills each table row in a single left-to-right pass.

A script-generated trace for the sample cases:

```
case 1, side 3: best 9
case 1, side 2: 2*2 = 4 <= 9, stop
case 2, side 5: best 16
case 2, side 4: 4*4 = 16 <= 16, stop
```

Both answers match the sample output. The trace shows the cutoff at work: the remaining sides are skipped.

## Code

**Reader and output buffer.** The reader loads all lines, then extracts numbers and grid symbols.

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

proc nextCell(data: string, pos: var int): char =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  result = data[pos]
  pos += 1
```

Blank lines between cases cause no trouble for the scanners.
The cell reader returns the next B, T, or dot.
One input buffer holds the whole file.

**Table build.** A row-wise pass fills `cumulative`, so each cell costs one add.

```nim
proc buildTable(data: string, pos: var int, rowCount, columnCount: int): seq[int32] =
  let stride = columnCount + 1
  var cumulative = newSeq[int32]((rowCount + 1) * stride)
  for rowIndex in 0 ..< rowCount:
    var rowTotal = 0'i32
    let currentBase = (rowIndex + 1) * stride
    let previousBase = rowIndex * stride
    for columnIndex in 0 ..< columnCount:
      let cellChar = nextCell(data, pos)
      var cellValue = 0'i32
      if cellChar == 'B':
        cellValue = 1
      elif cellChar == 'T':
        cellValue = -1
      rowTotal += cellValue
      cumulative[currentBase + columnIndex + 1] = cumulative[previousBase + columnIndex + 1] + rowTotal
  return cumulative
```

The extra zero row and column make the top and left edges cheap.
A 32-bit cell is enough because any sum stays inside ±10000.

**Square scan.** Sides run from the largest down, and the cutoff ends the scan early.

```nim
proc bestSquare(rowCount, columnCount: int, cumulative: seq[int32]): int32 =
  let stride = columnCount + 1
  let table = cast[ptr UncheckedArray[int32]](unsafeAddr cumulative[0])
  var best = 0'i32
  var sideLength = min(rowCount, columnCount)
  while sideLength >= 1:
    if sideLength * sideLength <= int(best):
      break
    let windowEnd = columnCount - sideLength
    var topRow = 0
    while topRow + sideLength <= rowCount:
      let upperBase = topRow * stride
      let lowerBase = (topRow + sideLength) * stride
      var bestRow = 0'i32
      var leftColumn = 0
      while leftColumn <= windowEnd:
        let squareTotal = table[lowerBase + leftColumn + sideLength] - table[upperBase + leftColumn + sideLength] - table[lowerBase + leftColumn] + table[upperBase + leftColumn]
        if squareTotal > bestRow:
          bestRow = squareTotal
        leftColumn += 1
      if bestRow > best:
        best = bestRow
      topRow += 1
    sideLength -= 1
  return best
```

`windowEnd` is the last legal left column for the current side.
The four table reads walk four fixed strides, so no per-square multiply runs.
An empty grid reports zero because `sideLength` starts at zero.

**Driver.** Each case builds its table, scans it, and appends one line.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 1 .. caseCount:
  let rowCount = nextInt(inputData, scanPos)
  let columnCount = nextInt(inputData, scanPos)
  let cumulative = buildTable(inputData, scanPos, rowCount, columnCount)
  let bestTotal = bestSquare(rowCount, columnCount, cumulative)
  appendOutput("Case " & $caseIndex & ": " & $bestTotal & "\n")

stdout.write outputBuffer
outputBuffer.setLen 0
```

The scanners consume cases in order, so blank lines and CRLF need no extra branch.
Output is buffered and flushed once at the end.

## Complexity

The table costs one cell pass; the square scan examines each valid square once and may stop before the small sides.

| phase | time | space |
|---|---|---|
| input read | one pass over input bytes | one input string |
| table build | one visit per grid cell | (r + 1)(c + 1) 32-bit integers |
| square scan | one look-up per square, largest sides first | block buffer |

Squares dominate the cost when r and c both reach 100.

| measure | Big O |
|---|---|
| time | O(r * c * min(r, c)) per case |
| space | O(r * c) |

Adding every square cell by hand would cost another factor of min(r, c) per case.
