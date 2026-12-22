# NPC2014H — Arithmetic Rectangle (SPOJ)

https://www.spoj.com/problems/NPC2014H/

## Problem

Find the largest rectangle inside a grid of integers where every row and every column forms an arithmetic progression (constant step between adjacent cells). Report its number of cells for each test case.

- Input: first integer `T`, the number of test cases.
- Each case gives `N` and `M`, then `N` rows of `M` non-negative integers `Aij`.
- Output: one line per case with the cell count of the largest valid rectangle.

These constraints and judge limits bound every valid input file.

| Item | Limit |
| :--- | :--- |
| Test cases `T` | `1 <= T <= 10000` |
| Grid size `N, M` | `1 <= N, M <= 3000` |
| Cell value `Aij` | `0 <= Aij <= 1000000000` |
| Input file size | at most `20 MB` |
| Time limit | `1s-1.5s` |
| Memory limit | `1536MB` |
| Source limit | `50000B` |

Every valid grid satisfies at least `min(N, 2) * min(M, 2)` because any pair of numbers forms an arithmetic progression.

Sample input:

```text
2
4 4
5 3 5 7
2 4 4 4
3 5 3 1
6 3 2 4
2 3
0 1 2
1 2 3
```

Sample output:

```text
9
6
```

## Idea

Slide a three-row stencil down the grid like a ruler checking equal spacing across triples, and turn each row into a histogram of bar heights. A monotonic stack (a list kept in increasing height order) scores every rectangle of height at least 3 in linear time per row. Checking every rectangle directly tries `O(N^2 * M^2)` boxes and times out on large grids.

## Why It Works

1. Any sequence of length 1 or 2 is an arithmetic progression, so the answer starts at `min(N, 2) * min(M, 2)`.
2. A row segment of length 3 or more is valid when every middle cell satisfies `leftVal + rightVal == 2 * midVal`.
3. A column segment of length 3 or more is valid when every middle cell satisfies `topVal + botVal == 2 * midVal`.
4. `upRow[colIdx]` stores how many consecutive rows ending at `rowIndex` satisfy the row triple test at `colIdx`.
5. `upCol[colIdx]` stores how many consecutive middle rows ending at `rowIndex - 1` satisfy the column triple test at `colIdx`.
6. Rectangles of height 1 or 2 check only `upRow`; rectangles of width 1 or 2 check only `upCol`.
7. For height `h >= 3` and width `w >= 3`, interior columns need `heightInner[colIdx] >= h`, while outer border columns need only `heightEnd[colIdx] >= h`.
8. When a bar pops from the monotonic stack with height `barHeight`, checking `barHeight`, `leftEnd`, and `rightEnd` covers every optimal height, including narrow three-column cases where both border columns end one row lower.
9. Because each cell value lies in `[0, 1000000000]`, both `leftVal + rightVal` and `midVal shl 1` stay within signed 32-bit integers (`2000000000 < 2147483647`).

Each term in the per-row state maps directly to a rectangle constraint.

| Term | Formula | Role |
| :--- | :--- | :--- |
| Row triple | `leftVal + rightVal == (midVal shl 1)` | True when three horizontal cells share one step |
| Column triple | `topVal + botVal == (midVal shl 1)` | True when three vertical cells share one step |
| `heightEnd[colIdx]` | `upCol[colIdx] + 2` | Tallest valid column run ending at `rowIndex` |
| `heightInner[colIdx]` | `min(upRow[colIdx], heightEnd[colIdx])` | Tallest valid interior column ending at `rowIndex` |
| Border width | `baseWidth + (leftEnd >= h) + (rightEnd >= h)` | Adds left and right columns that meet height `h` |

Tracking the sample `4 x 4` grid shows the best rectangle appearing on row 2.

| `rowIndex` | Values | `upRow[1..2]` | `upCol[0..3]` | `heightEnd[0..3]` | `heightInner[1..2]` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `0` | `5 3 5 7` | `0, 1` | `-` | `-` | `-` |
| `1` | `2 4 4 4` | `0, 2` | `-` | `-` | `-` |
| `2` | `3 5 3 1` | `0, 3` | `0, 1, 1, 1` | `2, 3, 3, 3` | `0, 3` |
| `3` | `6 3 2 4` | `0, 0` | `0, 0, 2, 0` | `2, 2, 4, 2` | `0, 0` |

At row `2`, column `2` pops with `barHeight = 3` and `baseWidth = 1`, both border columns have `heightEnd = 3`, and `3 * 3` yields `9`.

## Code

Bulk input reads stdin into one growing string buffer using `readChunkBytes = 1 shl 18`.

```nim
proc readAllInput() =
  while true:
    if totalBytes + readChunkBytes > inputData.len:
      inputData.setLen(inputData.len * 2)
    let bytesRead = stdin.readBuffer(addr inputData[totalBytes], readChunkBytes)
    if bytesRead <= 0:
      break
    totalBytes += bytesRead
  inputData.setLen(totalBytes)
```

- Loops until `readBuffer` returns `0` or less, then trims `inputData` to `totalBytes`.
- Handles arbitrarily split pipe reads and LF or CRLF endings with zero line allocation.
- Costs `O(B)` time for `B` input bytes.

The hand scanner parses each non-negative integer by byte value without allocating tokens.

```nim
proc nextInt(scanPos: var int): int32 =
  while scanPos < totalBytes:
    let byteVal = int(inputData[scanPos])
    if byteVal >= firstDigitValue and byteVal <= lastDigitValue:
      break
    inc scanPos
  var parsedValue: int32 = 0
  while scanPos < totalBytes:
    let byteVal = int(inputData[scanPos])
    if byteVal < firstDigitValue or byteVal > lastDigitValue:
      break
    parsedValue = parsedValue * 10'i32 + int32(byteVal - firstDigitValue)
    inc scanPos
  result = parsedValue
```

- Skips spaces, tabs, blank lines, and carriage returns safely because every cell is non-negative.
- Accumulates digits in `int32`, which fits `1000000000` with room to spare.
- Costs `O(1)` amortized time per input byte.

Buffered output collects answers in one string and flushes every `flushBlockBytes = 1 shl 18` bytes.

```nim
proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc appendAnswer(value: int32) =
  outputBuffer.add($value)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()
```

- Reuses `outputBuffer` via `setLen(0)` instead of allocating per flush.
- Avoids per-line system calls when `T` reaches `10000`.
- Costs `O(1)` amortized time per output byte.

Each row updates horizontal streaks in place using three rotating row slots (`prev2Slot`, `prev1Slot`, `currSlot`).

```nim
      if rowIndex == 0:
        for colIdx in 1 .. colCount - 2:
          let leftVal = rowBuf[currSlot][colIdx - 1]
          let midVal = rowBuf[currSlot][colIdx]
          let rightVal = rowBuf[currSlot][colIdx + 1]
          if leftVal + rightVal == (midVal shl 1):
            upRow[colIdx] = 1'i32
            inc singleRun
            let areaOne = singleRun + 2'i32
            if areaOne > bestArea:
              bestArea = areaOne
          else:
            upRow[colIdx] = 0'i32
            singleRun = 0'i32
      else:
        for colIdx in 1 .. colCount - 2:
          let leftVal = rowBuf[currSlot][colIdx - 1]
          let midVal = rowBuf[currSlot][colIdx]
          let rightVal = rowBuf[currSlot][colIdx + 1]
          if leftVal + rightVal == (midVal shl 1):
            let streak = upRow[colIdx] + 1'i32
            upRow[colIdx] = streak
            inc singleRun
            let areaOne = singleRun + 2'i32
            if areaOne > bestArea:
              bestArea = areaOne
            if streak >= 2'i32:
              inc doubleRun
              let areaTwo = (doubleRun + 2'i32) shl 1
              if areaTwo > bestArea:
                bestArea = areaTwo
            else:
              doubleRun = 0'i32
          else:
            upRow[colIdx] = 0'i32
            singleRun = 0'i32
            doubleRun = 0'i32
```

- Overwrites `upRow` on `rowIndex == 0`, so no array clear runs between test cases.
- Scores every `1 x w` run (`singleRun + 2`) and every `2 x w` run (`2 * (doubleRun + 2)`).
- Costs `O(colCount)` per row.

From `rowIndex >= 2`, column streaks update, score `h x 1` and `h x 2` rectangles, and populate `heightEnd` and `heightInner`.

```nim
      for colIdx in 0 ..< colCount:
        let colStreak = upCol[colIdx]
        let endHeight = colStreak + 2'i32
        heightEnd[colIdx] = endHeight
        if colStreak > 0'i32 and endHeight > bestArea:
          bestArea = endHeight
        if colIdx > 0:
          let prevStreak = upCol[colIdx - 1]
          let pairStreak = if prevStreak < colStreak: prevStreak else: colStreak
          if pairStreak > 0'i32:
            let areaPair = (pairStreak + 2'i32) shl 1
            if areaPair > bestArea:
              bestArea = areaPair
      if colCount >= 3:
        for colIdx in 1 .. colCount - 2:
          let rowStreak = upRow[colIdx]
          let endHeight = heightEnd[colIdx]
          heightInner[colIdx] = if rowStreak < endHeight: rowStreak else: endHeight
```

- `heightEnd` holds the border-column height limit while `heightInner` holds the stricter interior-column limit.
- Overwrites every read entry in `heightEnd` and `heightInner` each row, preventing stale state.
- Costs `O(colCount)` per row.

The monotonic stack evaluates every maximal bar interval in `heightInner[1 .. colCount - 2]`, plus border-lowered heights.

```nim
        var stackLen = 0
        for colIdx in 1 .. colCount - 1:
          let curHeight = if colIdx < colCount - 1: heightInner[colIdx] else: 0'i32
          while stackLen > 0 and heightInner[stackCol[stackLen - 1]] >= curHeight:
            let poppedCol = stackCol[stackLen - 1]
            dec stackLen
            let barHeight = heightInner[poppedCol]
            if barHeight >= 3'i32:
              let leftIn = if stackLen > 0: stackCol[stackLen - 1] + 1 else: 1
              let rightIn = colIdx - 1
              let baseWidth = int32(rightIn - leftIn + 1)
              let leftEnd = heightEnd[leftIn - 1]
              let rightEnd = heightEnd[rightIn + 1]
              var width = baseWidth
              if leftEnd >= barHeight:
                inc width
              if rightEnd >= barHeight:
                inc width
              let areaBase = barHeight * width
              if areaBase > bestArea:
                bestArea = areaBase
              if leftEnd >= 3'i32 and leftEnd < barHeight:
                var leftWidth = baseWidth + 1'i32
                if rightEnd >= leftEnd:
                  inc leftWidth
                let areaLeft = leftEnd * leftWidth
                if areaLeft > bestArea:
                  bestArea = areaLeft
              if rightEnd >= 3'i32 and rightEnd < barHeight:
                var rightWidth = baseWidth + 1'i32
                if leftEnd >= rightEnd:
                  inc rightWidth
                let areaRight = rightEnd * rightWidth
                if areaRight > bestArea:
                  bestArea = areaRight
          if colIdx < colCount - 1:
            stackCol[stackLen] = colIdx
            inc stackLen
```

- Using `0` at `colIdx == colCount - 1` flushes all remaining bars without touching out-of-bounds memory.
- Checking `leftEnd` and `rightEnd` catches narrow cases where lowering the height by one or more rows adds both border columns.
- Each column is pushed once and popped at most once, so the loop costs `O(colCount)` per row.

## Complexity

Total work scales linearly with the number of matrix cells across all test cases, while working arrays hold only three rows.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O(B)` | `O(B)` |
| Row and column streak updates | `O(sum(N * M))` | `O(max M)` |
| Monotonic stack per row | `O(sum(N * M))` | `O(max M)` |
| Output buffering | `O(T)` | `O(flushBlockBytes)` |
| **Total** | **`O(B + sum(N * M))`** | **`O(B + max M)`** |

Here `B` is the input byte length, which is at most `20 MB`. A naive scan over every sub-rectangle checks `O(N^2 * M^2)` boxes per case and cannot finish in time. This streaming histogram passes every row once and uses fixed `int32` arrays throughout.
