# BUZZOFF — Buzz Trouble (SPOJ)

https://www.spoj.com/problems/BUZZOFF/

## Problem

Given `N` interns with distinct IDs, choose any count `M` from `1` to `N` and take the `M` smallest IDs. Count all ways to line up those `M` interns so every intern sits at most one spot from its sorted position, modulo `1000000007`.

Input starts with `T`, the number of test cases. Each of the next `T` lines holds one positive integer `N`. Output `T` lines, each containing the answer for that `N` modulo `1000000007`.

This table lists the problem limits.

| Item | Limit |
| :--- | :--- |
| Test cases `T` | `1 <= T <= 10^4` |
| Interns `N` | `1 <= N <= 10^18` |
| Modulus | `1000000007` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The input can hold up to `10^4` values of `N` reaching `10^18`, so the algorithm must scale with `log N`.

Sample input:

```text
5
1
2
5
8
10
```

Sample output:

```text
1
3
19
87
231
```

## Idea

Counting valid lines works like tiling a sidewalk with single-step squares and two-step dominoes. Each intern either stays put (a square) or swaps with one neighbor (a domino), so the count for size `M` equals the Fibonacci number `F(M + 1)`.

Summing `F(M + 1)` from `M = 1` to `N` collapses to `F(N + 3) - 2`. Fast doubling (a logarithmic Fibonacci recurrence using binary bits) computes `F(N + 3) mod 1000000007` in about 60 steps per query. A naive loop that adds terms one by one costs `O(N)` per query and cannot finish for `N = 10^18`.

The closed form turns a sum over `10^18` sizes into one short bit loop.

## Why It Works

1. Label the `M` chosen interns `1, 2, ..., M` in sorted ID order. Every valid line keeps each intern `i` at position `i - 1`, `i`, or `i + 1`.
2. Look at intern `M`. Either intern `M` sits at position `M`, leaving a valid line of `1..M-1`. Or intern `M` sits at position `M - 1`, which forces intern `M - 1` into position `M` and leaves a valid line of `1..M-2`.
3. This gives the recurrence `f(M) = f(M - 1) + f(M - 2)` with `f(0) = 1` and `f(1) = 1`. Using standard Fibonacci indexing (`F(0) = 0, F(1) = 1`), `f(M) = F(M + 1)`.
4. The standard Fibonacci sum identity states `F(1) + F(2) + ... + F(k) = F(k + 2) - 1`. Dropping `F(1) = 1` yields `sum_{M=1}^{N} F(M + 1) = F(N + 3) - 2`.
5. Fast doubling advances `(F(k), F(k + 1))` to `(F(2k), F(2k + 1))` and optionally steps to `(F(2k + 1), F(2k + 2))`. Every intermediate product stays below `2 * (10^9 + 6)^2 < 9.22 * 10^18`, so signed 64-bit arithmetic never overflows.
6. Adding `modValue` before subtracting `2` keeps the final remainder in `[0, 1000000006]` when `F(N + 3) mod 1000000007` equals `0` or `1`.

This table defines every formula used in the reduction.

| Term | Formula | Meaning |
| :--- | :--- | :--- |
| `f(M)` | `F(M + 1)` | Valid lines for the `M` smallest IDs |
| `A(N)` | `F(N + 3) - 2` | Total valid lines across `1 <= M <= N` |
| `F(2k)` | `F(k) * (2 * F(k + 1) - F(k))` | Even doubling step modulo `1000000007` |
| `F(2k + 1)` | `F(k)^2 + F(k + 1)^2` | Odd doubling step modulo `1000000007` |

These four formulas replace the entire summation with 60 constant-time bit steps.

This table lists every valid line count and cumulative total for `M = 1` through `10`.

| `M` | `f(M)` | Total `A(M)` | `F(M + 3) - 2` |
| :--- | :--- | :--- | :--- |
| 1 | 1 | 1 | `3 - 2 = 1` |
| 2 | 2 | 3 | `5 - 2 = 3` |
| 3 | 3 | 6 | `8 - 2 = 6` |
| 4 | 5 | 11 | `13 - 2 = 11` |
| 5 | 8 | 19 | `21 - 2 = 19` |
| 6 | 13 | 32 | `34 - 2 = 32` |
| 7 | 21 | 53 | `55 - 2 = 53` |
| 8 | 34 | 87 | `89 - 2 = 87` |
| 9 | 55 | 142 | `144 - 2 = 142` |
| 10 | 89 | 231 | `233 - 2 = 231` |

Every entry matches the closed form and reproduces all five sample outputs.

For `N = 5`, the program sets `targetIndex = 8` (`1000` in binary) and traces these four steps.

| Step | Bit | Input `(fibCurrent, fibNext)` | `evenFib` | `oddFib` | Output `(fibCurrent, fibNext)` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 1 | `(0, 1)` | `0` | `1` | `(1, 1)` |
| 2 | 0 | `(1, 1)` | `1` | `2` | `(1, 2)` |
| 3 | 0 | `(1, 2)` | `3` | `5` | `(3, 5)` |
| 4 | 0 | `(3, 5)` | `21` | `34` | `(21, 34)` |

Subtracting `2` from `fibCurrent = 21` gives `19`, matching the sample answer for `N = 5`.

## Code

Header pragmas and named constants keep arithmetic exact and bounds predictable.

```nim
{.push checks: off.}
{.passC: "-O3".}

const modValue: int64 = 1000000007
const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const firstDigitValue = 48
const lastDigitValue = 57
const highestBitMask: int64 = 1'i64 shl 60
```

`highestBitMask` starts at `2^60` because `10^18 + 3 < 2^60`. Disabling runtime checks and naming digit offsets avoid hidden overhead and magic numbers. This setup runs in `O(1)`.

`readAllInput` loads standard input in 64 KiB chunks into one contiguous string.

```nim
proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(chunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(chunk[0]), bytesRead)
  result = inputData
```

Chunked raw reads handle CRLF endings, blank lines, missing trailing newlines, and long tokens cleanly. Total cost is linear in the input byte count `B`.

`readNextInt64` extracts the next unsigned integer directly from `inputData` using `scanPos`.

```nim
proc readNextInt64(inputData: string, scanPos: var int): int64 =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  var parsedValue: int64 = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    parsedValue = parsedValue * 10'i64 + int64(byteValue - firstDigitValue)
    inc scanPos
  result = parsedValue
```

This loop allocates no token strings and ignores leading zeros without overflowing. Its total work across the whole input is `O(B)`.

`fibModulo` computes `F(targetIndex) mod 1000000007` using fast doubling from the highest set bit.

```nim
proc fibModulo(targetIndex: int64): int64 =
  var fibCurrent: int64 = 0
  var fibNext: int64 = 1
  var bitMask: int64 = highestBitMask
  while bitMask > 0 and (targetIndex and bitMask) == 0:
    bitMask = bitMask shr 1
  while bitMask > 0:
    let doubledPlus = (2'i64 * fibNext + modValue - fibCurrent) mod modValue
    let evenFib = (fibCurrent * doubledPlus) mod modValue
    let oddFib = (fibCurrent * fibCurrent + fibNext * fibNext) mod modValue
    if (targetIndex and bitMask) == 0:
      fibCurrent = evenFib
      fibNext = oddFib
    else:
      fibCurrent = oddFib
      fibNext = (evenFib + oddFib) mod modValue
    bitMask = bitMask shr 1
  result = fibCurrent
```

Adding `modValue` inside `doubledPlus` prevents negative remainders before the modulo. The loop executes at most `floor(log2(targetIndex)) + 1` iterations, taking `O(log N)` time and `O(1)` space.

`countArrangements` applies the sum identity and wraps negative differences back into the modulus range.

```nim
proc countArrangements(internCount: int64): int64 =
  let targetFib = fibModulo(internCount + 3'i64)
  result = (targetFib + modValue - 2'i64) mod modValue
```

Adding `modValue` before subtracting `2` prevents negative output when `targetFib` is `0` or `1`. Cost is `O(log N)`.

`main` reads all input once, answers all `T` queries, and writes buffered blocks of 256 KiB.

```nim
proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = int(readNextInt64(inputData, scanPos))
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  for caseIndex in 0 ..< testCount:
    let internCount = readNextInt64(inputData, scanPos)
    let answer = countArrangements(internCount)
    outputBuffer.add $answer
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
```

Reusing `outputBuffer` with `setLen 0` caps output memory at 256 KiB and avoids per-line flush calls. Total driver cost is `O(B + T log N)`.

## Complexity

Let `B` be the input byte size, `T` the number of test cases, and `N_max` the largest query value.

This table breaks down the time and space cost by phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk input read | `O(B)` | `O(B)` |
| Digit scanning | `O(B)` | `O(1)` |
| Fast doubling (`T` queries) | `O(T log N_max)` | `O(1)` |
| Buffered output | `O(T)` | `O(flushBlockBytes)` |
| **Total** | **`O(B + T log N_max)`** | **`O(B + flushBlockBytes)`** |

Total runtime stays bounded by `O(B + T log N_max)` with constant per-query state.

The naive approach sums `f(1)` through `f(N)` inside each query and takes `O(T * N_max)` time, which fails completely at `N = 10^18`. Fast doubling finishes every query in at most 60 constant-time bit steps.
