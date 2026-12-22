# RATAR — Ratar (SPOJ)

https://www.spoj.com/problems/RATAR/

## Problem

An $N \times N$ square grid holds signed integer incomes in its unit cells. Count the pairs of axis-aligned rectangular subgrids that share the same total income and touch at a single corner point.

The first line gives $N$. Each of the next $N$ lines contains $N$ space-separated integers $A_{i,j}$ describing row $i$.

Print one integer: the total number of valid pairs.

This table lists the input bounds and judge limits.

| Item | Limit |
| --- | --- |
| Grid side $N$ | $1 \le N \le 50$ |
| Cell income $A_{i,j}$ | $-1000 < A_{i,j} < 1000$ |
| Time limit | 0.1 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

Every rectangle sum lies in $[-2{,}497{,}500, 2{,}497{,}500]$, and the maximum pair count is $867{,}361{,}250$ when all cells equal $0$.

Sample input:

```text
3
1 2 3
2 3 4
3 4 8
```

Sample output:

```text
7
```

## Idea

Think of pinning two rectangular tiles onto a shared grid corner from opposite diagonal quadrants.

For each interior grid vertex (`splitRow`, `splitCol`), two rectangles touch only at that vertex if they sit either top-left and bottom-right, or top-right and bottom-left. We build a 2D prefix sum table (a grid storing sums from the top-left corner), count the sums on the smaller quadrant in a stamped flat array (`sumBuckets`), and add matches from the opposite quadrant.

Scanning every rectangle pair directly takes $O(N^8)$ time, which exceeds the time limit even for $N = 50$.

Counting pinned quadrants per vertex solves the problem in $O(N^4)$ time with no hash table and no clearing loop.

## Why It Works

1. Two axis-aligned rectangles intersect at a single point if and only if that point is an interior grid vertex $(R, C)$ with $1 \le R, C \le N - 1$.
2. At $(R, C)$, valid pairs belong to two disjoint orientations: top-left with bottom-right, or top-right with bottom-left.
3. Flipping the grid horizontally turns top-right and bottom-left into top-left and bottom-right, so one helper function counts both orientations.
4. Both quadrants at $(R, C)$ share the same 2D prefix-sum expression: `P[R][C] - P[r][C] - P[R][c] + P[r][c]`.
5. Each quadrant contains at most $\min(RC, (N-R)(N-C)) \le N^2 / 4 = 625$ rectangles on the inserted side, fitting inside the lower 12 bits of a `uint32` slot.
6. The upper 20 bits of each slot store `currentStamp` (a pass counter), so incrementing the counter resets the whole table in $O(1)$ time.

This table defines every term used by the corner-counting pass.

| Term | Meaning |
| --- | --- |
| `gridSize` | Side length $N$ of the square grid |
| `prefixSum` | 2D prefix sums of the original grid |
| `mirrorPrefix` | 2D prefix sums of the horizontally mirrored grid |
| `splitRow`, `splitCol` | Coordinates $(R, C)$ of the shared interior corner |
| `maxSumMagnitude` | Shift constant $2{,}500{,}000$ mapping negative sums to non-negative indices |
| `sumBuckets` | Packed `uint32` table holding `(stamp, count)` per shifted sum |
| `currentStamp` | Monotonic pass counter incremented once per vertex and orientation |

Every rectangle sum maps directly to one array slot with zero collision overhead.

This table traces the sample input ($3 \times 3$ grid) across all four interior vertices.

| Vertex `(R, C)` | Top-left sums | Bottom-right sums | TL–BR | Top-right sums | Bottom-left sums | TR–BL |
| --- | --- | --- | --- | --- | --- | --- |
| `(1, 1)` | `[1]` | `[3, 7, 7, 19]` | 0 | `[2, 5]` | `[2, 5]` | 2 |
| `(1, 2)` | `[2, 3]` | `[4, 12]` | 0 | `[3]` | `[3, 5, 7, 12]` | 1 |
| `(2, 1)` | `[2, 3]` | `[4, 12]` | 0 | `[3, 5, 7, 12]` | `[3]` | 1 |
| `(2, 2)` | `[3, 5, 5, 8]` | `[8]` | 1 | `[4, 7]` | `[4, 7]` | 2 |

Adding all eight match counts gives $0 + 2 + 0 + 1 + 0 + 1 + 1 + 2 = 7$, matching the sample output.

## Code

Shared constants size the prefix tables, shifted bucket array, packed bit masks, and I/O buffers.

```nim
const
  maxGridSize = 50
  maxSumMagnitude = 2_500_000
  bucketTableSize = maxSumMagnitude * 2 + 1
  countBits = 12
  countMask = (1'u32 shl countBits) - 1'u32
  stampMask = not countMask
  inputBufferBytes = 1 shl 16
  outputBufferBytes = 1 shl 18
  firstDigitCode = 48
```

`maxSumMagnitude` keeps every index within `[0, 5_000_000]`. The 12-bit `countMask` covers the maximum $625$ counts per inserted side.

These globals hold static buffers and tables for the whole run.

```nim
var
  inputBuffer: array[inputBufferBytes, char]
  inputCursor: int
  inputLength: int
  outputBuffer: array[outputBufferBytes, char]
  outputLength: int
  prefixSum: array[maxGridSize + 1, array[maxGridSize + 1, int32]]
  mirrorPrefix: array[maxGridSize + 1, array[maxGridSize + 1, int32]]
  sumBuckets: array[bucketTableSize, uint32]
  currentStamp: uint32
```

Keeping all arrays global avoids heap allocation and stack pressure.

Bulk input reading refills one buffer and parses signed integers by walking bytes.

```nim
proc refillInput(): bool =
  inputCursor = 0
  inputLength = readBuffer(stdin, addr inputBuffer[0], inputBufferBytes)
  result = inputLength > 0

proc readNextByte(ch: var char): bool =
  if inputCursor >= inputLength:
    if not refillInput():
      return false
  ch = inputBuffer[inputCursor]
  inc inputCursor
  return true

proc readNextInt(parsed: var int32): bool =
  var ch = '\0'
  while true:
    if not readNextByte(ch):
      return false
    if ch > ' ':
      break
  var isNegative = false
  if ch == '-':
    isNegative = true
    if not readNextByte(ch):
      return false
  var accumulator: int32 = 0
  while ch >= '0' and ch <= '9':
    accumulator = accumulator * 10'i32 + int32(ord(ch) - firstDigitCode)
    if not readNextByte(ch):
      break
  if isNegative:
    parsed = -accumulator
  else:
    parsed = accumulator
  return true
```

Checking `ch == '-'` preserves negative cell incomes. Skipping bytes up to `' '` accepts spaces, tabs, blank lines, and CRLF line endings.

Buffered output formats the 64-bit count into a single block and flushes once at exit.

```nim
proc flushOutput() =
  if outputLength > 0:
    discard writeBuffer(stdout, addr outputBuffer[0], outputLength)
    outputLength = 0

proc appendInt64(value: int64) =
  if outputLength + 32 > outputBufferBytes:
    flushOutput()
  if value == 0'i64:
    outputBuffer[outputLength] = '0'
    inc outputLength
    return
  var digits: array[24, char]
  var digitCount = 0
  var remaining = value
  while remaining > 0'i64:
    let quotient = remaining div 10'i64
    digits[digitCount] = char(firstDigitCode + int(remaining - quotient * 10'i64))
    inc digitCount
    remaining = quotient
  while digitCount > 0:
    dec digitCount
    outputBuffer[outputLength] = digits[digitCount]
    inc outputLength
```

The explicit zero branch ensures `N = 1` prints `0`. Writing digits in reverse then popping keeps formatting allocation-free.

`countDiagonalPairs` sweeps every interior corner, inserts the smaller quadrant into `sumBuckets`, and sums matches from the opposite quadrant.

```nim
proc countDiagonalPairs(
  gridPrefix: var array[maxGridSize + 1, array[maxGridSize + 1, int32]];
  gridSize: int
): int64 =
  var totalPairs: int64 = 0
  for splitRow in 1 ..< gridSize:
    for splitCol in 1 ..< gridSize:
      let topLeftCount = splitRow * splitCol
      let bottomRightCount = (gridSize - splitRow) * (gridSize - splitCol)
      var insertRowStart, insertRowEnd, insertColStart, insertColEnd: int
      var queryRowStart, queryRowEnd, queryColStart, queryColEnd: int
      if topLeftCount <= bottomRightCount:
        insertRowStart = 0
        insertRowEnd = splitRow - 1
        insertColStart = 0
        insertColEnd = splitCol - 1
        queryRowStart = splitRow + 1
        queryRowEnd = gridSize
        queryColStart = splitCol + 1
        queryColEnd = gridSize
      else:
        insertRowStart = splitRow + 1
        insertRowEnd = gridSize
        insertColStart = splitCol + 1
        insertColEnd = gridSize
        queryRowStart = 0
        queryRowEnd = splitRow - 1
        queryColStart = 0
        queryColEnd = splitCol - 1
      let anchorSum = gridPrefix[splitRow][splitCol] + maxSumMagnitude
      inc currentStamp
      let stampTag = currentStamp shl countBits
      for row in insertRowStart .. insertRowEnd:
        let rowBase = anchorSum - gridPrefix[row][splitCol]
        for col in insertColStart .. insertColEnd:
          let bucketIndex = int(rowBase - gridPrefix[splitRow][col] + gridPrefix[row][col])
          let entry = sumBuckets[bucketIndex]
          if (entry and stampMask) == stampTag:
            sumBuckets[bucketIndex] = entry + 1'u32
          else:
            sumBuckets[bucketIndex] = stampTag or 1'u32
      for row in queryRowStart .. queryRowEnd:
        let rowBase = anchorSum - gridPrefix[row][splitCol]
        for col in queryColStart .. queryColEnd:
          let bucketIndex = int(rowBase - gridPrefix[splitRow][col] + gridPrefix[row][col])
          let entry = sumBuckets[bucketIndex]
          if (entry and stampMask) == stampTag:
            totalPairs += int64(entry and countMask)
  return totalPairs
```

Choosing the smaller side keeps the inserted count at or below $625$ and reduces writes to `sumBuckets`. Both loops evaluate the same prefix-sum formula because the opposite signs cancel on the bottom-right quadrant.

`main` reads the grid, builds both prefix tables, sums both diagonal passes, and flushes output.

```nim
proc main() =
  var rawSize: int32 = 0
  if not readNextInt(rawSize):
    return
  let gridSize = int(rawSize)
  for row in 1 .. gridSize:
    var runningRowSum: int32 = 0
    for col in 1 .. gridSize:
      var cellIncome: int32 = 0
      discard readNextInt(cellIncome)
      runningRowSum += cellIncome
      prefixSum[row][col] = prefixSum[row - 1][col] + runningRowSum
  for row in 1 .. gridSize:
    let fullRowSum = prefixSum[row][gridSize]
    for col in 1 .. gridSize:
      mirrorPrefix[row][col] = fullRowSum - prefixSum[row][gridSize - col]
  let totalPairs =
    countDiagonalPairs(prefixSum, gridSize) +
    countDiagonalPairs(mirrorPrefix, gridSize)
  appendInt64(totalPairs)
  outputBuffer[outputLength] = '\n'
  inc outputLength
  flushOutput()

main()
```

Computing `mirrorPrefix` directly from `prefixSum` avoids storing the original cell matrix. Calling `countDiagonalPairs` twice covers every valid corner orientation exactly once.

## Complexity

This table breaks down time and space across each phase, where $V = 2 \cdot 2{,}500{,}000 + 1$ is the shifted sum span.

| Phase | Time | Space |
| --- | --- | --- |
| Read input and build `prefixSum` | $O(N^2)$ | $O(N^2)$ |
| Build `mirrorPrefix` | $O(N^2)$ | $O(N^2)$ |
| Two `countDiagonalPairs` passes | $O(N^4)$ | $O(V)$ |
| Format and flush output | $O(1)$ | $O(1)$ |
| Total | $O(N^4)$ | $O(N^2 + V)$ |

The dominant term is $O(N^4)$ time and $O(V)$ space, roughly $6 \times 10^6$ constant-time array steps and $20\text{ MB}$ of memory at $N = 50$.

Comparing every pair of rectangles directly takes $O(N^8)$ time, which is orders of magnitude slower.
