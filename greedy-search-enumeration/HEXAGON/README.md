# HEXAGON — Hexagon (SPOJ)

<https://www.spoj.com/problems/HEXAGON/>

## Problem

Cover a 19-cell hexagonal board with 19 distinct pieces drawn from 27 possible triples, one number per board direction. Every row in each direction must carry one number throughout. Maximize the sum of 15 row scores, where a row score is its number times its length.

Input: a test count, then three lines of three different positive integers per test. Output: `Test #i`, the highest score, and a blank line.

The bounds from the statement:

| Item | Bound |
|---|---|
| Board cells | 19 |
| Rows per direction | 5, with lengths 3, 4, 5, 4, 3 |
| Pieces | 27, each used at most once |
| Judge limit | 13.33 s, 1536 MB |

The 1296 valid coverings drive the design; the numbers only score them.

The sample case:

```
1
9 4 3
8 5 2
7 6 1
```

```
Test #1
308

```

The blank line follows every case.

## Idea

Separate the board from the numbers. Imagine stamping one number onto each row first: once all 15 row numbers are chosen, the piece at every cell is forced by the three rows crossing there.

A valid stamping assigns one of three numbers to each of the 15 rows, so a direct listing has `3^15` options. Most stampings repeat a piece and are illegal. Only 1296 stampings use 19 distinct pieces. Enumerate those once, then score each with the given numbers.

Each test case scores 1296 fixed stampings in constant arithmetic. Searching piece assignments directly would revisit the same geometric constraints for every test case.

Geometry is precomputed; numbers are applied later.

## Why It Works

1. Give every cell three row indices, one per direction, each from 0 to 4.
2. A row stamping is three maps from five row indices to three values.
3. Each cell then holds the piece whose three numbers are the stamped values of its rows.
4. A stamping is legal exactly when the 19 cells hold 19 different pieces.
5. Row lengths are 3, 4, 5, 4, 3, so a uniform row contributes its number times its length.

The terms of the computation:

| Term | Meaning |
|---|---|
| `boardCells` | the 19 cells with three row indices each |
| `firstPairs` | legal stampings of the first two directions |
| `labelConfigs` | all 1296 legal three-direction stampings |
| `pieceNumber` | base-three encoding of one piece |
| `bestScore` | largest row-score total over all stampings |

The table fixes the work; the input only supplies prices.

For the sample, the best stamping puts value 9 in every length-3 row of the first direction. It puts value 5 in the length-4 rows of the second direction. It puts value 3 in the length-5 row of the first direction. The 15 row contributions sum to 308.

Raising any input number never lowers the maximum, since the same stamping remains available.

## Code

**Reader and writer.** Input becomes one buffer; output stays in one string.

```nim
import sequtils

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const coordinateLimit = 2
const coordinateValues = 3
const boardCellCount = 19
const pieceCount = 27
const rowCount = 5
const directionCount = 3
const rowLengths = [3, 4, 5, 4, 3]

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
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

`rowLengths` is the shared row-size table. `nextInt` skips whitespace without allocating tokens.

**Stamping decoder.** One base-three code becomes five row labels.

```nim
proc decodeLabel(code: int): array[rowCount, int] =
  var remaining = code
  for position in countdown(rowCount - 1, 0):
    result[position] = remaining mod coordinateValues
    remaining = remaining div coordinateValues
```

The loop fills positions from right to left. Each code from 0 to 242 yields a distinct stamping.

**Board and legal stampings.** Cells are built once, then filtered twice.

```nim
type BoardCell = tuple[xIndex: int, yIndex: int, zIndex: int]

var boardCells = newSeq[BoardCell](0)
for xCoordinate in -coordinateLimit .. coordinateLimit:
  for yCoordinate in -coordinateLimit .. coordinateLimit:
    let zCoordinate = -xCoordinate - yCoordinate
    if zCoordinate >= -coordinateLimit and zCoordinate <= coordinateLimit:
      boardCells.add((xCoordinate + coordinateLimit, yCoordinate + coordinateLimit,
                      zCoordinate + coordinateLimit))

var firstPairs = newSeq[tuple[firstLabels: array[rowCount, int],
                              secondLabels: array[rowCount, int]]](0)
for firstCode in 0 ..< 243:
  let firstLabels = decodeLabel(firstCode)
  for secondCode in 0 ..< 243:
    let secondLabels = decodeLabel(secondCode)
    var usedPieces = repeat(false, 45)
    var validPair = true
    for cell in boardCells:
      let pieceNumber = (firstLabels[cell.xIndex] * 3 + secondLabels[cell.yIndex]) * 5 + cell.zIndex
      if usedPieces[pieceNumber]:
        validPair = false
        break
      usedPieces[pieceNumber] = true
    if validPair:
      firstPairs.add((firstLabels, secondLabels))

var labelConfigs = newSeq[array[directionCount * rowCount, int]](0)
for firstPair in firstPairs:
  for thirdCode in 0 ..< 243:
    let thirdLabels = decodeLabel(thirdCode)
    var usedPieces = repeat(false, pieceCount)
    var validTriple = true
    for cell in boardCells:
      let pieceNumber = firstPair.firstLabels[cell.xIndex] * 9 +
                        firstPair.secondLabels[cell.yIndex] * 3 + thirdLabels[cell.zIndex]
      if usedPieces[pieceNumber]:
        validTriple = false
        break
      usedPieces[pieceNumber] = true
    if validTriple:
      var config: array[directionCount * rowCount, int]
      for rowIndex in 0 ..< rowCount:
        config[rowIndex] = firstPair.firstLabels[rowIndex]
        config[rowCount + rowIndex] = firstPair.secondLabels[rowIndex]
        config[2 * rowCount + rowIndex] = thirdLabels[rowIndex]
      labelConfigs.add config
```

The third row index has five values, so the first key uses base five and a 45-slot table. The final key uses base three and 27 slots. `labelConfigs` holds 1296 stampings.

**Driver.** Each test case scores the fixed stampings and writes one block.

```nim
let testCount = nextInt(inputData, scanPos)
for caseNumber in 1 .. testCount:
  var directionValues: array[directionCount, array[coordinateValues, int]]
  for directionIndex in 0 ..< directionCount:
    for valueIndex in 0 ..< coordinateValues:
      directionValues[directionIndex][valueIndex] = nextInt(inputData, scanPos)
  var bestScore = 0
  for config in labelConfigs:
    var totalScore = 0
    for directionIndex in 0 ..< directionCount:
      for rowIndex in 0 ..< rowCount:
        let valueIndex = config[directionIndex * rowCount + rowIndex]
        totalScore += rowLengths[rowIndex] * directionValues[directionIndex][valueIndex]
    if totalScore > bestScore:
      bestScore = totalScore
  appendOutput("Test #" & $caseNumber & "\n")
  appendOutput($bestScore & "\n\n")

stdout.write outputBuffer
outputBuffer.setLen 0
```

Each stamping costs 15 multiplications. The blank line follows every case, including the last.

## Complexity

The work splits into three phases.

| Phase | Time | Space |
|---|---|---|
| Build board and stampings | 243 squared pair checks plus 243 third maps | 1296 stampings |
| Per test case | 15 terms per stamping | constant |
| Output write | one write per 256 KiB block | block buffer |

Precomputation runs once before any test case.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | O(3^10 * 19) to build, plus O(1296 * 15) per case |
| Space | O(1296 * 15) plus input and block buffers |

Searching piece placements per test case would repeat the geometric work; scoring fixed stampings does it once.
