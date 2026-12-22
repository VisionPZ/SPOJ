# XIXO — brownie (SPOJ)

<https://www.spoj.com/problems/XIXO/>

## Problem

You are given an `R x C` grid of non-negative integer chip counts. You first slice the grid horizontally into `A` strips, then slice each strip independently into `B` vertical pieces.

Find the largest possible chip count of the smallest resulting piece among all `A * B` pieces.

Line 1 gives four integers: `R`, `C`, `A`, and `B`. Lines `2` to `R + 1` each give `C` integers for one row. Output a single integer.

The table below lists the input bounds and judge limits.

| Item | Bound |
| :--- | :--- |
| Grid dimensions | `1 <= R <= 500`, `1 <= C <= 500` |
| Piece counts | `1 <= A <= R`, `1 <= B <= C` |
| Cell chip count | `0 <= Nij <= 4,000` |
| Total chips | At most `1,000,000,000` |
| Time limit | `1000 ms` |
| Source cap | `50,000 B` |

Every sum fits in a signed 64-bit integer with wide margin.

Sample input:

```text
5 4 4 2
1 2 2 1
3 1 1 1
2 0 1 3
1 1 1 1
1 1 1 1
```

Sample output:

```text
3
```

## Idea

Imagine slicing a pan of brownies row by row, sealing each strip the moment it yields enough rich pieces. Binary search guesses a minimum piece size `targetChips`, and a greedy sweep checks whether `A * B` valid pieces exist.

Column prefix sums turn any strip's column totals into one subtraction per column. Checking one guess takes at most `O(R * C)` work, beating naive cut enumeration by an exponential factor.

Binary search reduces the task to a simple yes-or-no packing check.

## Why It Works

1. Monotonicity holds: if a valid cut achieves at least `targetChips`, it also achieves any smaller threshold.
2. Within a fixed strip, all column sums are non-negative, so taking the earliest column reaching `targetChips` never hurts later pieces.
3. Extending a strip downward only increases column sums, so cutting the earliest feasible strip leaves the largest remaining grid for the remaining strips.
4. Any leftover columns merge into the strip's last piece, and any leftover rows merge into the last strip without lowering any sum.
5. No valid cut can beat `totalChips div (A * B)`, because `A * B` pieces sum to `totalChips`.

The table below summarizes each term in the feasibility check.

| Term | Formula | Meaning |
| :--- | :--- | :--- |
| `minStripChips` | `targetChips * needPieces` | Minimum total chips required in one strip |
| Strip total | `rowPrefix[nextRow] - rowPrefix[startRow]` | Chips in rows `startRow .. nextRow - 1` |
| Remaining bound | `totalChips - rowPrefix[startRow]` | Chips left for all remaining strips |
| Column sum | `colPrefix[nextOffset + col] - colPrefix[startOffset + col]` | Chips in column `col` of the current strip |

These four expressions prune hopeless rows and avoid resetting any column array.

On the sample (`R=5, C=4, A=4, B=2`), `totalChips` is `26`, so `highChips` starts at `26 div 8 = 3`. For `targetChips = 3`, `minStripChips` is `6`:

```text
rows 0..0: col_sums=[1, 2, 2, 1], pieces=[(0, 1, 3), (2, 3, 3)] -> cut (strip 1)
rows 1..1: col_sums=[3, 1, 1, 1], pieces=[(0, 0, 3), (1, 3, 3)] -> cut (strip 2)
rows 2..2: col_sums=[2, 0, 1, 3], pieces=[(0, 2, 3), (3, 3, 3)] -> cut (strip 3)
rows 3..3: sum=4 < 6, keep extending
rows 3..4: col_sums=[2, 2, 2, 2], pieces=[(0, 1, 4), (2, 3, 4)] -> cut (strip 4)
RESULT: feasible
```

Four feasible strips appear, so the answer is `3`.

## Code

The full program lives in [solution.nim](solution.nim).

Role: bulk stdin reader that doubles capacity until EOF. It reads raw bytes regardless of blank lines, tabs, or `CRLF` endings in `O(input bytes)` time.

```nim
proc readAllInput(): string =
  var buffer = newString(readChunkBytes)
  var totalBytes = 0
  while true:
    if totalBytes == buffer.len:
      buffer.setLen(buffer.len * 2)
    let gotBytes = stdin.readBuffer(addr buffer[totalBytes], buffer.len - totalBytes)
    if gotBytes <= 0:
      break
    totalBytes += gotBytes
  buffer.setLen(totalBytes)
  return buffer
```

Role: hand integer scanner walking `inputData` by index. It uses `int(ch) - 48`, handles leading zeros, and parses without allocating token strings.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen:
    let byteVal = int(inputData[scanPos])
    if byteVal >= firstDigitValue and byteVal <= lastDigitValue:
      break
    scanPos += 1
  var parsedValue = 0
  while scanPos < dataLen:
    let byteVal = int(inputData[scanPos])
    if byteVal < firstDigitValue or byteVal > lastDigitValue:
      break
    parsedValue = parsedValue * 10 + (byteVal - firstDigitValue)
    scanPos += 1
  return parsedValue
```

Role: greedy feasibility check for one candidate `targetChips`. It stops early when remaining chips fall short, skips thin rows, and finishes in `O(R * C)` worst-case time.

```nim
proc canPartition(colPrefix: seq[int32], rowPrefix: seq[int64],
                  rowCount, colCount, needStrips, needPieces: int,
                  targetChips: int64): bool =
  let minStripChips = targetChips * int64(needPieces)
  let totalChips = rowPrefix[rowCount]
  var startRow = 0
  var startOffset = 0
  var stripCount = 0
  for rowIndex in 0 ..< rowCount:
    let remainingStrips = int64(needStrips - stripCount)
    if totalChips - rowPrefix[startRow] < minStripChips * remainingStrips:
      return false
    let nextRow = rowIndex + 1
    if rowPrefix[nextRow] - rowPrefix[startRow] < minStripChips:
      continue
    let nextOffset = nextRow * colCount
    var pieceCount = 0
    var pieceSum: int64 = 0
    for colIndex in 0 ..< colCount:
      pieceSum += int64(colPrefix[nextOffset + colIndex] - colPrefix[startOffset + colIndex])
      if pieceSum >= targetChips:
        pieceCount += 1
        pieceSum = 0
        if pieceCount == needPieces:
          stripCount += 1
          if stripCount == needStrips:
            return true
          startRow = nextRow
          startOffset = nextOffset
          break
  return false
```

Role: prefix builder, upper-mid binary search, and block-buffered output writer. Upper-mid `(lowChips + highChips + 1) div 2` avoids an infinite loop when `lowChips + 1 == highChips`.

```nim
  var colPrefix = newSeq[int32]((rowCount + 1) * colCount)
  var rowPrefix = newSeq[int64](rowCount + 1)
  for rowIndex in 0 ..< rowCount:
    let prevOffset = rowIndex * colCount
    let currOffset = prevOffset + colCount
    var rowSum: int64 = 0
    for colIndex in 0 ..< colCount:
      let cellChips = nextInt(inputData, scanPos)
      colPrefix[currOffset + colIndex] = colPrefix[prevOffset + colIndex] + int32(cellChips)
      rowSum += int64(cellChips)
    rowPrefix[rowIndex + 1] = rowPrefix[rowIndex] + rowSum
  let totalChips = rowPrefix[rowCount]
  var lowChips: int64 = 0
  var highChips: int64 = totalChips div (int64(needStrips) * int64(needPieces))
  while lowChips < highChips:
    let midChips = (lowChips + highChips + 1) div 2
    if canPartition(colPrefix, rowPrefix, rowCount, colCount, needStrips, needPieces, midChips):
      lowChips = midChips
    else:
      highChips = midChips - 1
  var outputBuffer = newStringOfCap(32)
  outputBuffer.add($lowChips)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

## Complexity

The table below gives the time and space cost of each phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O(R * C)` | `O(input bytes)` |
| Prefix table build | `O(R * C)` | `O(R * C)` |
| Binary search (`S = totalChips / (A * B)`) | `O(R * C * log S)` | `O(1)` |
| Output buffer write | `O(1)` | `O(1)` |
| Total | `O(R * C * log S)` | `O(R * C + input bytes)` |

For `R = C = 500`, `colPrefix` uses roughly `1 MB` as 32-bit integers, and `log2(S)` is at most `30`.

A naive dynamic program over row and column cut positions takes `O(R^2 * C^2 * (A + B))` time, far past the limit.

Binary search with flat column prefix sums keeps both memory and runtime small.
