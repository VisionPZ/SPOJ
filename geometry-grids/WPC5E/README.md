# WPC5E — Galaxy distances (SPOJ)

https://www.spoj.com/problems/WPC5E/

## Problem

Given a list of `n` unique galaxy positions `A(1)` through `A(n)`, find the largest pairwise distance `Dist(i, j) = |i^2 - j^2| + |A(i)^2 - A(j)^2|`. Repeat this calculation for `T` independent test cases.

**Input**

- First line: integer `T`, the number of test cases.
- For each test case, first line: integer `n`, the number of galaxies numbered `1` to `n`.
- Second line: `n` space-separated unique integers `A(i)`.

**Output**

- `T` lines, each containing one integer: the maximum `Dist(i, j)` for that test case.

The table below lists the problem constraints and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Test cases `T` | `1 <= T <= 10` |
| Galaxies per case `n` | `2 <= n <= 10^5` |
| Position `A(i)` | `1 <= A(i) <= 10^9`, all unique per case |
| Time limit | `2 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The largest possible answer is `(10^5)^2 - 1 + (10^9)^2 - 1 = 1000000009999999998`, which fits in signed 64-bit integer arithmetic.

**Sample input**

```text
1
2
4 3
```

**Sample output**

```text
10
```

## Idea

Checking every pair of galaxies is like measuring every diagonal across a city grid, when only the farthest two corners matter. Treat each galaxy as a 2D point `(i^2, A(i)^2)` and measure Manhattan distance (sum of horizontal and vertical gaps). Rotate the axes by 45 degrees by tracking `i^2 + A(i)^2` and `i^2 - A(i)^2` as you read the input.

For each galaxy, compute both numbers in constant `O(1)` time and update four running extremes: `minSum`, `maxSum`, `minDiff`, and `maxDiff`. After reading all `n` galaxies, return the larger of `maxSum - minSum` and `maxDiff - minDiff`. Checking every pair directly costs `O(n^2)` time, which exceeds the time limit at `n = 10^5`.

One streaming pass replaces quadratic pair checks with four running bounds and zero array storage.

## Why It Works

1. Write `x_i = i^2` and `y_i = A(i)^2`. The distance is `|x_i - x_j| + |y_i - y_j|`.
2. Any sum of two absolute values equals the maximum of four signed combinations: `+(x_i - x_j) + (y_i - y_j)`, `+(x_i - x_j) - (y_i - y_j)`, `-(x_i - x_j) + (y_i - y_j)`, and `-(x_i - x_j) - (y_i - y_j)`.
3. Grouping terms by index gives `max(|(x_i + y_i) - (x_j + y_j)|, |(x_i - y_i) - (x_j - y_j)|)`.
4. Taking the maximum over all pairs decouples `i` and `j`, so each term reaches its peak at the global maximum minus the global minimum.
5. Since `n >= 2` and `i^2` is strictly increasing, the maximum distance is positive, so the winning pair has `i != j`.
6. Both `x_i + y_i` and `x_i - y_i` stay within `[-10^18, 10^18 + 10^10]`, well inside signed `int64` range (`2^63 - 1 > 9.22 * 10^18`).

The table below maps each algebraic term to its code variable.

| Formula term | Meaning | Code variable |
| :--- | :--- | :--- |
| `i` | 1-based galaxy number | `galaxyIdx` |
| `A(i)` | Position of galaxy `i` | `position` |
| `i^2` | Squared galaxy index | `indexSq` |
| `A(i)^2` | Squared galaxy position | `posSq` |
| `i^2 + A(i)^2` | Sum coordinate | `sumVal` |
| `i^2 - A(i)^2` | Difference coordinate | `diffVal` |
| `max(u) - min(u)` | Span along the sum axis | `sumSpan` |
| `max(v) - min(v)` | Span along the difference axis | `diffSpan` |

The table below traces `n = 4` with positions `[3, 1, 5, 2]`.

| `galaxyIdx` | `position` | `indexSq` | `posSq` | `sumVal` | `diffVal` |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 3 | 1 | 9 | 10 | -8 |
| 2 | 1 | 4 | 1 | 5 | 3 |
| 3 | 5 | 9 | 25 | 34 | -16 |
| 4 | 2 | 16 | 4 | 20 | 12 |

Here `sumSpan = 34 - 5 = 29` and `diffSpan = 12 - (-16) = 28`, so the answer is `29` from the interior pair `(2, 3)` rather than the endpoints `(1, 4)` (distance `20`).

## Code

Fixed-size buffers and constants keep memory flat and avoid per-token allocation.

```nim
const
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  digitBuf: array[32, char]
```

- `inputBufSize` and `outputBufSize` each hold 256 KiB for bulk `readBuffer` and `writeBuffer` transfers.
- `flushMargin` reserves 64 bytes so writing one 64-bit integer and newline never overflows `outputBuf`.
- `digitBuf` formats digits on the stack with zero heap allocations.
- Cost: `O(1)` memory allocated once before input starts.

The byte reader refills `inputBuf` once per 256 KiB chunk and serves single bytes in constant time.

```nim
proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool {.inline.} =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true
```

- `refillInput` returns `false` at EOF so callers stop cleanly without throwing exceptions.
- `nextByte` avoids calling into the OS on every byte by advancing `inputPos` inside `inputBuf`.
- Cost: `O(1)` amortized per input byte.

The integer scanner skips whitespace, reads an optional sign, and accumulates digits into `int64`.

```nim
proc readNextInt64(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var negative = false
  if ch == '-':
    negative = true
    if not nextByte(ch):
      return false
  elif ch == '+':
    if not nextByte(ch):
      return false
  var acc: int64 = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + int64(ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  if negative:
    acc = -acc
  parsed = acc
  return true
```

- Skipping `ch <= ' '` handles spaces, tabs, blank lines, and CRLF line endings.
- Checking `'-'` and `'+'` prevents silently dropping a sign character.
- Breaking when `nextByte` returns `false` handles files that lack a trailing newline.
- Cost: `O(digits)` per parsed integer.

The buffered writer emits non-negative 64-bit integers and newlines directly into `outputBuf`.

```nim
proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeInt64(value: int64) =
  if outputPos + flushMargin >= outputBufSize:
    flushOutput()
  var current = value
  if current == 0:
    outputBuf[outputPos] = '0'
    inc outputPos
    return
  var digitCount = 0
  while current > 0:
    let remainder = current mod 10
    digitBuf[digitCount] = char(firstDigitCode + int(remainder))
    inc digitCount
    current = current div 10
  var writeIdx = digitCount - 1
  while writeIdx >= 0:
    outputBuf[outputPos] = digitBuf[writeIdx]
    inc outputPos
    dec writeIdx

proc writeNewline() {.inline.} =
  outputBuf[outputPos] = '\n'
  inc outputPos
```

- Checking `outputPos + flushMargin >= outputBufSize` before each integer guarantees room for the digits plus the newline.
- The `current == 0` branch ensures zero writes as `'0'` rather than an empty line.
- `flushOutput` executes once per block and once at program exit.
- Cost: `O(digits)` per answer, amortized `O(1)` syscalls.

The solver loop streams each test case in one pass and updates the four axis extremes.

```nim
proc solve() =
  var testCountRaw: int64 = 0
  if not readNextInt64(testCountRaw):
    return
  let testCount = int(testCountRaw)
  var testIdx = 0
  while testIdx < testCount:
    var galaxyCountRaw: int64 = 0
    if not readNextInt64(galaxyCountRaw):
      break
    let galaxyCount = int(galaxyCountRaw)
    var minSum: int64 = 0
    var maxSum: int64 = 0
    var minDiff: int64 = 0
    var maxDiff: int64 = 0
    var galaxyIdx = 1
    while galaxyIdx <= galaxyCount:
      var position: int64 = 0
      if not readNextInt64(position):
        break
      let indexVal = int64(galaxyIdx)
      let indexSq = indexVal * indexVal
      let posSq = position * position
      let sumVal = indexSq + posSq
      let diffVal = indexSq - posSq
      if galaxyIdx == 1:
        minSum = sumVal
        maxSum = sumVal
        minDiff = diffVal
        maxDiff = diffVal
      else:
        if sumVal < minSum:
          minSum = sumVal
        if sumVal > maxSum:
          maxSum = sumVal
        if diffVal < minDiff:
          minDiff = diffVal
        if diffVal > maxDiff:
          maxDiff = diffVal
      inc galaxyIdx
    let sumSpan = maxSum - minSum
    let diffSpan = maxDiff - minDiff
    let bestDist = if sumSpan >= diffSpan: sumSpan else: diffSpan
    writeInt64(bestDist)
    writeNewline()
    inc testIdx
  flushOutput()

solve()
```

- Resetting `minSum`, `maxSum`, `minDiff`, and `maxDiff` when `galaxyIdx == 1` prevents state leaking across test cases and avoids sentinel magic values.
- Using `int64` for `indexVal`, `indexSq`, `posSq`, `sumVal`, `diffVal`, and `bestDist` prevents 32-bit overflow up to `10^18 + 10^10`.
- Calling `flushOutput` after the loop writes the final partial block before exit.
- Cost: `O(n)` per test case and `O(1)` auxiliary space.

## Complexity

The table below reports time and space for each phase and the whole run, where `S` is the sum of `n` across all `T` test cases and `B` is the input size in bytes.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk input reading and parsing | `O(B)` | `O(1)` (256 KiB buffer) |
| Extremes sweep per test case | `O(n)` | `O(1)` |
| Buffered output formatting | `O(T)` | `O(1)` (256 KiB buffer) |
| Total | `O(B + S)` | `O(1)` |

In contrast, comparing every pair directly takes `O(n^2)` time per test case, around `5 * 10^9` pair checks at `n = 10^5`. With `T = 10`, the linear sweep handles at most `10^6` galaxy records in constant extra memory.
