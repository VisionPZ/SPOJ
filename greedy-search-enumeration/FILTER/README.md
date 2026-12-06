# FILTER — Median Filter (SPOJ)

<https://www.spoj.com/problems/FILTER/>

## Problem

Recover the range of possible black-pixel counts from a filtered black-and-white image. The filter replaces each pixel by the majority of its `3x3` window, and edge pixels repeat the nearest real pixel. Report the largest count minus the smallest count, or `Impossible`.

Each case gives `W H`, then `H` lines of `W` characters chosen from `#` and `.`. A line `0 0` ends the input. Print `Case X: difference`.

| item | bound |
|---|---|
| width W | 1 to 8 |
| height H | 1 to 8 |
| cases | until the `0 0` line |
| judge limit | 3567 ms, 1536 MB |

The small image size makes row-by-row enumeration practical.

Sample input:

```
5 5
#####
#####
#####
#####
#####
4 4
####
####
####
####
4 4
#...
....
....
...#
4 4
.#.#
#.#.
.#.#
#.#.
0 0
```

Sample output:

```
Case 1: 10
Case 2: 6
Case 3: 2
Case 4: Impossible
```

## Idea

Treat each possible original row as a tile and lay the image row by row, keeping the smallest and largest black count that reaches every pair of recent rows. The filter output for a row depends only on that row and its two neighbors, so a state holds two rows. That is the whole trick: a table of row pairs replaces an impossible search over `2^(W*H)` images.

Each row is a bitmask. A column of a row contributes a 3-bit window count, and a filtered pixel is black when the three rows sum to five or more in that column. For a fixed row pair, every column falls into one of five classes, so the filtered row of any third row is four bit operations on precomputed masks.

The program also transposes the image when `W > H`. The filter is symmetric, so the answer does not change, and the row width becomes `min(W, H)`. A single `8x1` case then costs a width-1 table instead of a width-8 table.

A precomputed table groups every row triple by its filtered row, so a case sweeps only the triples that can produce the requested output. The table is built once per width and shared by all cases.

## Why It Works

1. A filtered pixel is black when at least five of its nine window cells are black.
2. Edge repetition makes the window depend only on the three nearby rows.
3. A column count for one row is a 3-bit window; the filtered bit is the sum of three such counts against five.
4. For a fixed row pair, each column has a class: sum at least five, four, three, two, or at most one. The class fixes what the third row must supply.
5. Knowing rows `r-1` and `r` lets us test row `r` once row `r+1` is chosen.
6. A state holds two rows, so there are at most `2^(2W)` states.
7. Minimum and maximum costs update independently along each transition.
8. Transposing keeps the row width at `min(W, H)` and leaves the answer unchanged.

| term | meaning |
|---|---|
| `filteredRows` | given image encoded as one bitmask per row |
| `stateMinimum` | fewest black pixels reaching a row-pair state |
| `stateMaximum` | most black pixels reaching a row-pair state |
| `TripleTable` | row triples grouped by their filtered middle row |
| `pairMasks` | four column classes for a row pair |

A brute trace over the third sample image finds `59` valid originals. Their black counts run from `4` to `6`, giving difference `2`.

## Code

**Reader and bit counts.** The scanner reads image lines as bitmasks.

```nim
const flushBlockBytes = 1 shl 17
const maxStateCount = 1 shl 16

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

proc nextImageRow(data: string, pos: var int, widthValue: int): int =
  while pos < data.len and (data[pos] == '\n' or data[pos] == '\r' or data[pos] == ' ' or data[pos] == '\t'):
    pos += 1
  var rowMask = 0
  for columnIndex in 0 .. widthValue - 1:
    if pos < data.len and data[pos] == '#':
      rowMask = rowMask or (1 shl columnIndex)
    pos += 1
  return rowMask

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var popcountValues = newSeq[int](256)
for valueIndex in 0 .. 255:
  var remaining = valueIndex
  var countBits = 0
  while remaining > 0:
    countBits += remaining and 1
    remaining = remaining div 2
  popcountValues[valueIndex] = countBits
```

The whole stream is read once.
Rows become column bitmasks.
Black counts come from a 256-entry table.

**Filter masks.** Each row gets the columns where its 3-bit window reaches one, two, or three.

```nim
  var pairMasks = newSeq[uint32](rowValues * rowValues)
  for upperRow in 0 .. rowValues - 1:
    for middleRow in 0 .. rowValues - 1:
      var fiveMask = 0
      var fourMask = 0
      var threeMask = 0
      var twoMask = 0
      for columnIndex in 0 .. widthValue - 1:
        let totalCount = int(windowCounts[upperRow * widthValue + columnIndex]) + int(windowCounts[middleRow * widthValue + columnIndex])
        if totalCount >= 5:
          fiveMask = fiveMask or (1 shl columnIndex)
        elif totalCount == 4:
          fourMask = fourMask or (1 shl columnIndex)
        elif totalCount == 3:
          threeMask = threeMask or (1 shl columnIndex)
        elif totalCount == 2:
          twoMask = twoMask or (1 shl columnIndex)
      pairMasks[upperRow * rowValues + middleRow] = uint32(fiveMask) or (uint32(fourMask) shl 8) or (uint32(threeMask) shl 16) or (uint32(twoMask) shl 24)
```

Four byte classes fit in one `uint32`.
The four masks are the only state a row pair needs.

**Triple table.** A counting sort groups all triples by their filtered middle row.

```nim
  var counts = newSeq[int](rowValues)
  for baseIndex in 0 .. rowValues * rowValues - 1:
    let packed = pairMasks[baseIndex]
    let fiveMask = packed and 0xFF
    let fourMask = (packed shr 8) and 0xFF
    let threeMask = (packed shr 16) and 0xFF
    let twoMask = (packed shr 24) and 0xFF
    for lowerRow in 0 .. rowValues - 1:
      let filteredRow = int(fiveMask or (fourMask and uint32(atLeastOne[lowerRow])) or (threeMask and uint32(atLeastTwo[lowerRow])) or (twoMask and uint32(atLeastThree[lowerRow])))
      counts[filteredRow] += 1
  var starts = newSeq[int](rowValues + 1)
  for valueIndex in 0 .. rowValues - 1:
    starts[valueIndex + 1] = starts[valueIndex] + counts[valueIndex]
  var cursors = newSeq[int](rowValues)
  for valueIndex in 0 .. rowValues - 1:
    cursors[valueIndex] = starts[valueIndex]
  var bases = cast[ptr UncheckedArray[uint16]](alloc(starts[rowValues] * 2))
  var followers = cast[ptr UncheckedArray[uint8]](alloc(starts[rowValues]))
  for baseIndex in 0 .. rowValues * rowValues - 1:
    let packed = pairMasks[baseIndex]
    let fiveMask = packed and 0xFF
    let fourMask = (packed shr 8) and 0xFF
    let threeMask = (packed shr 16) and 0xFF
    let twoMask = (packed shr 24) and 0xFF
    let baseValue = uint16(baseIndex)
    for lowerRow in 0 .. rowValues - 1:
      let filteredRow = int(fiveMask or (fourMask and uint32(atLeastOne[lowerRow])) or (threeMask and uint32(atLeastTwo[lowerRow])) or (twoMask and uint32(atLeastThree[lowerRow])))
      let writeAt = cursors[filteredRow]
      bases[writeAt] = baseValue
      followers[writeAt] = uint8(lowerRow)
      cursors[filteredRow] += 1
```

One pass counts, a second pass fills.
Each triple stores its row pair once and its lower row once.
Width eight needs about 50 MB for this table.

**Row-pair DP.** States keep two recent rows and two extreme costs.

```nim
  for stateIndex in 0 .. stateCount - 1:
    stateMinimum[stateIndex] = -1
    stateMaximum[stateIndex] = -1
  for firstIndex in firstStarts[filteredRows[0]] .. firstStarts[filteredRows[0] + 1] - 1:
    let stateIndex = int(firstStates[firstIndex])
    let upperRow = stateIndex shr widthValue
    let lowerRow = stateIndex and rowValueMask
    let blackCount = popcountValues[upperRow] + popcountValues[lowerRow]
    stateMinimum[stateIndex] = blackCount
    stateMaximum[stateIndex] = blackCount
  var anyReachable = false
  for stateIndex in 0 .. stateCount - 1:
    if stateMinimum[stateIndex] >= 0:
      anyReachable = true
      break
  if not anyReachable:
    return "Impossible"
  for rowIndex in 1 .. heightValue - 2:
    for stateIndex in 0 .. stateCount - 1:
      nextMinimum[stateIndex] = -1
      nextMaximum[stateIndex] = -1
    let targetRow = filteredRows[rowIndex]
    for entryIndex in starts[targetRow] .. starts[targetRow + 1] - 1:
      let baseIndex = int(bases[entryIndex])
      if stateMinimum[baseIndex] < 0:
        continue
      let lowerRow = int(followers[entryIndex])
      let stateIndex = ((baseIndex and rowValueMask) shl widthValue) + lowerRow
      let addedCost = popcountValues[lowerRow]
      let candidateMinimum = stateMinimum[baseIndex] + addedCost
      let candidateMaximum = stateMaximum[baseIndex] + addedCost
      if candidateMinimum < nextMinimum[stateIndex] or nextMinimum[stateIndex] < 0:
        nextMinimum[stateIndex] = candidateMinimum
      if candidateMaximum > nextMaximum[stateIndex]:
        nextMaximum[stateIndex] = candidateMaximum
    swap(stateMinimum, nextMinimum)
    swap(stateMaximum, nextMaximum)
    anyReachable = false
    for stateIndex in 0 .. stateCount - 1:
      if stateMinimum[stateIndex] >= 0:
        anyReachable = true
        break
    if not anyReachable:
      return "Impossible"
```

The first row repeats upward, so its row pairs are cached by filtered row.
An empty state set means no original image exists.
Each row builds its costs in a fresh buffer, so a dead case stops at once.

**Case loop.** The driver transposes wide images and prints one difference per case.

```nim
  var bestMinimum = 1000
  var bestMaximum = -1
  let targetRow = filteredRows[heightValue - 1]
  for stateIndex in 0 .. stateCount - 1:
    if stateMinimum[stateIndex] < 0:
      continue
    let middleRow = stateIndex and rowValueMask
    if filteredFor(pairMasks[stateIndex], middleRow, atLeastOne, atLeastTwo, atLeastThree) != targetRow:
      continue
    if stateMinimum[stateIndex] < bestMinimum:
      bestMinimum = int(stateMinimum[stateIndex])
    if stateMaximum[stateIndex] > bestMaximum:
      bestMaximum = int(stateMaximum[stateIndex])
  if bestMaximum < 0:
    return "Impossible"
  return $(bestMaximum - bestMinimum)

var caseNumber = 1
while true:
  let inputWidth = nextInt(inputData, scanPos)
  let inputHeight = nextInt(inputData, scanPos)
  if inputWidth == 0 and inputHeight == 0:
    break
  var filteredRows = newSeq[int](inputHeight)
  for rowIndex in 0 .. inputHeight - 1:
    filteredRows[rowIndex] = nextImageRow(inputData, scanPos, inputWidth)
  var widthValue = inputWidth
  var heightValue = inputHeight
  if inputWidth > inputHeight:
    var transposed = newSeq[int](inputWidth)
    for columnIndex in 0 .. inputWidth - 1:
      var rowMask = 0
      for rowIndex in 0 .. inputHeight - 1:
        if ((filteredRows[rowIndex] shr columnIndex) and 1) == 1:
          rowMask = rowMask or (1 shl rowIndex)
      transposed[columnIndex] = rowMask
    filteredRows = transposed
    widthValue = inputHeight
    heightValue = inputWidth
  appendOutput("Case " & $caseNumber & ": " & solveImage(widthValue, heightValue, filteredRows))
  outputBuffer.add '\n'
  caseNumber += 1

stdout.write outputBuffer
outputBuffer.setLen 0
```

A width wider than the height becomes its transpose.
Row lines supply exactly `W` characters each.
The final flush writes the answer buffer.

## Complexity

Let `w = min(W, H)`. The table is built once per width and reused for all cases.

| phase | time | space |
|---|---|---|
| table build | one pass over `2^(3w)` row triples | grouped triples, 3 bytes each |
| first row | cached lists over `2^(2w)` row pairs | 2 bytes per pair |
| input read | one pass over image characters | one input string |
| row DP | `H` sweeps over grouped triples | two buffers of two cost arrays |
| output | one buffered line per case | 128 KiB block buffer |

Width eight has `256` row values, and the biggest filtered-row group holds about `910,000` triples.

| measure | Big O |
|---|---|
| time per width | `O(2^(3w) * w)` to build |
| time per case | `O(H * G)` where `G` is the largest filtered-row group |
| space | `O(2^(3w))` table bytes plus two state arrays |

Brute force would test all `2^(W*H)` original images.
The row DP tests only consistent row pairs.
