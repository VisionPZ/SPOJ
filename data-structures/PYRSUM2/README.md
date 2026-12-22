# PYRSUM2 — Pyramid Sums 2 (SPOJ)

Problem URL: https://www.spoj.com/problems/PYRSUM2/

## Problem

You stack square blocks across columns numbered `1` through `1000000` and answer range sum queries after each build command. Each pyramid has odd width `w`, midpoint `centre`, height `H = (w + 1) / 2`, and `H^2` total blocks.

### Input

- Line 1 holds integer `N`, the number of operations.
- Each of the next `N` lines is either `build centre w` or `count left right`.

### Output

Print the inclusive block count in columns `left` through `right` for each `count` command, one integer per line. Sums may exceed 32-bit integers, so counters use `int64`.

This table lists the stated constraints and judge limits.

| Item | Value |
| --- | --- |
| Columns | `1 <= column <= 1000000` |
| Operations `N` | `1 <= N <= 200000` |
| Pyramid height | `H = (w + 1) / 2` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

All sums fit comfortably inside signed 64-bit integers.

### Sample

Input:

```text
3
build 5 3
build 6 5
count 4 7
```

Output:

```text
12
```

## Idea

Think of each pyramid's slope changes instead of storing every block column by column. A pyramid's second difference has only three non-zero points, so a Fenwick tree tracks three weighted sums per index in `O(log M)` time per operation. A naive loop paints up to `1000000` columns on each build and times out.

## Why It Works

1. A pyramid with `leftEdge`, `centerColumn`, and `rightEdge` rises by `1` per column up to `centerColumn`, then falls by `1` per column to `rightEdge`.
2. Taking the first difference turns the triangle into a step of `+1` on `leftEdge .. centerColumn` and `-1` on `centerColumn + 1 .. rightEdge`.
3. Taking the second difference leaves only three point updates: `+1` at `leftEdge`, `-2` at `centerColumn + 1`, and `+1` at `rightEdge + 2`.
4. Rebuilding the prefix sum through `limitColumn` multiplies each second-difference entry at index `i` by `(limitColumn - i + 1) * (limitColumn - i + 2) / 2`.
5. Expanding that weight gives `(limitColumn + 1) * (limitColumn + 2) * sumConst - (limitColumn * 2 + 3) * sumLinear + sumQuad`, divided by `2`.
6. Storing `sumConst`, `sumLinear`, and `sumQuad` inside one `FenwickNode` keeps all three values together in memory for every tree step.
7. If a pyramid extends left of column `1`, `applyBuild` injects the exact starting height and slope at columns `1` and `2`.
8. Each `count` query returns `prefixBlocks(rightColumn) - prefixBlocks(leftColumn - 1)` after clamping to `1 .. 1000000`.

This table maps each key term to its role in the program.

| Term | Meaning |
| --- | --- |
| `maxColumn` | Largest valid column index, `1000000` |
| `treeNodes` | Fenwick tree storing `FenwickNode` triples |
| `sumConst` | Prefix sum of second-difference values `E[i]` |
| `sumLinear` | Prefix sum of weighted values `i * E[i]` |
| `sumQuad` | Prefix sum of weighted values `i * i * E[i]` |

Every term corresponds to one array or field in the code.

### Worked Example

Consider the sample commands `build 5 3`, `build 6 5`, and `count 4 7`. The first build gives `leftEdge = 4`, `centerColumn = 5`, `rightEdge = 6`. The second build gives `leftEdge = 4`, `centerColumn = 6`, `rightEdge = 8`.

This table shows the combined non-zero second-difference entries after both builds.

| Column `i` | `E[i]` | `i * E[i]` | `i * i * E[i]` |
| --- | --- | --- | --- |
| `4` | `2` | `8` | `32` |
| `6` | `-2` | `-12` | `-72` |
| `7` | `-2` | `-14` | `-98` |
| `8` | `1` | `8` | `64` |
| `10` | `1` | `10` | `100` |

Only entries at indices `i <= 7` affect `prefixBlocks(7)`.

For `limitColumn = 3`, all three sums are `0`, so `prefixBlocks(3) = 0`. For `limitColumn = 7`, the tree returns `totalConst = -2`, `totalLinear = -18`, and `totalQuad = -138`. Evaluating `doubleSum = 8 * 9 * (-2) - 17 * (-18) + (-138) = 24` and shifting right by `1` produces `12`.

## Code

Bulk input reads all of stdin into one string buffer in fixed chunks.

```nim
proc readAllInput(): string =
  var inputData = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr chunkBuffer[0], bytesRead)
  result = inputData
```

This avoids per-line syscall overhead and keeps blank lines, tabs, and CRLF endings untouched. Total cost is linear in input bytes.

Hand scanners skip whitespace, read each command's first letter, and parse non-negative integers directly from byte offsets.

```nim
proc skipSpaces(inputData: string, scanPos: var int) {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen and ord(inputData[scanPos]) <= spaceCode:
    inc scanPos

proc nextCommandKind(inputData: string, scanPos: var int): int {.inline.} =
  skipSpaces(inputData, scanPos)
  let totalLen = inputData.len
  if scanPos >= totalLen:
    return 0
  let firstByte = ord(inputData[scanPos])
  while scanPos < totalLen and ord(inputData[scanPos]) > spaceCode:
    inc scanPos
  if firstByte == buildLowerCode or firstByte == buildUpperCode:
    return 1
  if firstByte == countLowerCode or firstByte == countUpperCode:
    return 2
  result = 0

proc nextInt(inputData: string, scanPos: var int): int {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen and (ord(inputData[scanPos]) < firstDigitCode or ord(inputData[scanPos]) > lastDigitCode):
    inc scanPos
  var value = 0
  while scanPos < totalLen:
    let digit = ord(inputData[scanPos]) - firstDigitCode
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  result = value
```

Leading zeros and repeated spaces are skipped without allocating substrings. Parsing runs in `O(input bytes)`.

Buffered output formats 64-bit answers into `outputBuffer` and flushes in blocks of `flushThreshold` bytes.

```nim
proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc appendAnswer(value: int64) =
  if outputBuffer.len + 32 >= flushThreshold:
    flushOutput()
  var remaining = value
  var digitCount = 0
  if remaining == 0:
    digitScratch[0] = '0'
    digitCount = 1
  else:
    while remaining > 0:
      let quotient = remaining div 10
      digitScratch[digitCount] = char(firstDigitCode + int(remaining - quotient * 10))
      inc digitCount
      remaining = quotient
  var writeIndex = outputBuffer.len
  outputBuffer.setLen(writeIndex + digitCount + 1)
  var pos = digitCount - 1
  while pos >= 0:
    outputBuffer[writeIndex] = digitScratch[pos]
    inc writeIndex
    dec pos
  outputBuffer[writeIndex] = '\n'
```

Reusing `outputBuffer` via `setLen(0)` avoids repeated allocations. One final `flushOutput()` call prints any remaining lines.

One Fenwick tree stores all three weighted moments together and answers prefix sums using integer arithmetic.

```nim
proc addSecondDiff(columnIndex: int, delta: int64) {.inline.} =
  if columnIndex > maxColumn:
    return
  let linearDelta = delta * int64(columnIndex)
  let quadDelta = linearDelta * int64(columnIndex)
  var cursor = columnIndex
  while cursor <= maxColumn:
    treeNodes[cursor].sumConst = treeNodes[cursor].sumConst + delta
    treeNodes[cursor].sumLinear = treeNodes[cursor].sumLinear + linearDelta
    treeNodes[cursor].sumQuad = treeNodes[cursor].sumQuad + quadDelta
    cursor = cursor + (cursor and -cursor)

proc prefixBlocks(limitColumn: int): int64 {.inline.} =
  if limitColumn <= 0:
    return 0
  var totalConst: int64 = 0
  var totalLinear: int64 = 0
  var totalQuad: int64 = 0
  var cursor = limitColumn
  while cursor > 0:
    totalConst = totalConst + treeNodes[cursor].sumConst
    totalLinear = totalLinear + treeNodes[cursor].sumLinear
    totalQuad = totalQuad + treeNodes[cursor].sumQuad
    cursor = cursor - (cursor and -cursor)
  let colVal = int64(limitColumn)
  let doubleSum = (colVal + 1) * (colVal + 2) * totalConst - (colVal * 2 + 3) * totalLinear + totalQuad
  result = doubleSum shr 1
```

Grouping the three moments inside `FenwickNode` keeps each tree walk on contiguous bytes. Both procedures touch at most `20` slots for `maxColumn = 1000000`.

Pyramid updates apply three second-difference point updates, with clipping branches if a pyramid crosses column `1`.

```nim
proc applyBuild(centerColumn, widthValue: int) {.inline.} =
  if widthValue <= 0:
    return
  let heightValue = (widthValue + 1) shr 1
  let leftEdge = centerColumn - heightValue + 1
  let rightEdge = centerColumn + heightValue - 1
  if rightEdge < 1 or leftEdge > maxColumn:
    return
  if leftEdge >= 1:
    addSecondDiff(leftEdge, 1)
    if centerColumn + 1 <= maxColumn:
      addSecondDiff(centerColumn + 1, -2)
    if rightEdge + 2 <= maxColumn:
      addSecondDiff(rightEdge + 2, 1)
  elif centerColumn >= 1:
    addSecondDiff(1, int64(2 - leftEdge))
    if maxColumn >= 2:
      addSecondDiff(2, int64(leftEdge - 1))
    if centerColumn + 1 <= maxColumn:
      addSecondDiff(centerColumn + 1, -2)
    if rightEdge + 2 <= maxColumn:
      addSecondDiff(rightEdge + 2, 1)
  else:
    addSecondDiff(1, int64(rightEdge))
    if maxColumn >= 2:
      addSecondDiff(2, int64(-rightEdge - 1))
    if rightEdge + 2 <= maxColumn:
      addSecondDiff(rightEdge + 2, 1)
```

Updates beyond `maxColumn` are skipped because queries never read past column `1000000`. Each build completes in constant tree calls.

The driver parses every operation, dispatches builds and range queries, and flushes output once at the end.

```nim
proc main() =
  let inputData = readAllInput()
  if inputData.len == 0:
    return
  outputBuffer = newStringOfCap(flushThreshold)
  var scanPos = 0
  let operationCount = nextInt(inputData, scanPos)
  for opIndex in 0 ..< operationCount:
    let commandKind = nextCommandKind(inputData, scanPos)
    if commandKind == 0:
      break
    let firstArg = nextInt(inputData, scanPos)
    let secondArg = nextInt(inputData, scanPos)
    if commandKind == 1:
      applyBuild(firstArg, secondArg)
    else:
      var leftColumn = firstArg
      var rightColumn = secondArg
      if leftColumn < 1:
        leftColumn = 1
      if rightColumn > maxColumn:
        rightColumn = maxColumn
      if leftColumn > rightColumn:
        appendAnswer(0)
      else:
        appendAnswer(prefixBlocks(rightColumn) - prefixBlocks(leftColumn - 1))
  flushOutput()
```

Empty inputs exit immediately, and inverted or out-of-range queries safely output `0`.

## Complexity

Let `M = 1000000` be the column limit and `N` be the number of operations.

This table lists the time and memory bounds for each part of the program.

| Part | Time | Space |
| --- | --- | --- |
| Input read and scan | `O(input bytes)` | `O(input bytes)` |
| Each `build` | `O(log M)` | `O(1)` extra |
| Each `count` | `O(log M)` | `O(1)` extra |
| Fenwick tree `treeNodes` | `O(1)` static init | `O(M)` (`24` bytes per column) |
| Total | `O(N log M + input + output)` | `O(M + input bytes)` |

Even `200000` operations perform at most a few million integer additions across `treeNodes`.
