# BOARD1 — Board (SPOJ)

https://www.spoj.com/problems/BOARD1/

## Problem

A board has fields numbered `0` through `n`, and each middle field `i` holds an integer `a_i` (positive, zero, or negative). A pawn starts on field `0`, moves left or right by at most `k` fields per step, and stops on field `n`. Every visited field loses its number, and the goal is to maximize the sum of the unvisited numbers.

Input gives `n` (`1 <= n <= 1000`), `k` (`1 <= k <= n`), and the `n - 1` integers `a_1` through `a_{n-1}`. Fields `0` and `n` carry no values because the pawn always visits both. Output one integer per test case on its own line: the maximum remaining sum.

This table lists the problem bounds and judge limits.

| Item | Value |
| --- | --- |
| Field count `n` | `1 <= n <= 1000` |
| Max step `k` | `1 <= k <= n` |
| Field values `a_i` | Arbitrary integers (positive, zero, or negative) |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The statement leaves `a_i` unbounded, so the sum can exceed signed 64-bit integers.

Sample input (first example):

```text
5
5
15
5
8
15
```

Sample output (first example):

```text
43
```

Sample input (second example):

```text
5
2
15
5
8
15
```

Sample output (second example):

```text
30
```

## Idea

The pawn can never benefit from walking backward, like stepping across stones over a stream from left to right. Any set of cleared stones forms a valid walk if and only if consecutive visited stones stay within distance `k`. So we minimize the sum of cleared stones using dynamic programming (saving earlier best costs) and a monotonic deque (a sliding list keeping the cheapest recent stone), then subtract that cost from the total sum.

Each field enters and leaves the deque at most once, so each test case runs in `O(n)` time. A direct scan over the previous `k` fields takes `O(n * k)` time, and checking every subset takes `O(2^n)` time.

## Why It Works

1. Let `V` be the set of cleared fields, sorted as `0 = v_0 < v_1 < ... < v_m = n`.
2. If any gap `v_{j+1} - v_j` exceeds `k`, no step crosses from `v_j` to `v_{j+1}`, so field `n` stays unreachable.
3. If every gap is at most `k`, walking directly `v_0 -> v_1 -> ... -> v_m` clears the exact same set `V`. Backtracking cannot reach any extra field without keeping every gap at most `k`.
4. Maximizing the remaining sum `sum(a_i for i not in V)` equals `totalSum - min(sum(a_i for i in V))`.
5. Define `dp[i]` as the minimum cleared sum to reach and clear field `i`, with `dp[0] = 0` and `a_n = 0`.
6. Each state equals `a_i + min(dp[j] for max(0, i - k) <= j < i)`.
7. Keeping candidate pairs `(index, dp)` in increasing order of both fields puts the window minimum at the deque front in `O(1)` amortized time.
8. Two 64-bit limbs represent signed 128-bit values (`BigInt`), preventing overflow even when every `a_i` hits 64-bit limits.

This table lists each term in the recurrence and its role.

| Term | Meaning |
| --- | --- |
| `totalSum` | Sum of `a_1` through `a_{n-1}` |
| `fieldIdx` | Current field index from `1` to `n` |
| `minPrev` | Left edge `fieldIdx - maxStep` of the reachable window |
| `dequeVal[head]` | Minimum `dp` value inside `[minPrev, fieldIdx - 1]` |
| `bestCost` | Minimum cleared sum to reach and clear `fieldIdx` |
| `totalSum - bestCost` | Answer at `fieldIdx = fieldCount` |

At `fieldIdx = fieldCount`, `fieldValue` is zero, so `bestCost` equals the minimum cleared sum over all valid walks.

Worked example for `n = 5, k = 2, a = [15, 5, 8, 15]` (`totalSum = 43`):

```text
init: deque = [(0, 0)]
i = 1, a = 15:  drop none, front = (0, 0),  dp = 15, deque = [(0, 0), (1, 15)]
i = 2, a = 5:   drop none, front = (0, 0),  dp = 5,  pop (1, 15), deque = [(0, 0), (2, 5)]
i = 3, a = 8:   drop 0,    front = (2, 5),  dp = 13, deque = [(2, 5), (3, 13)]
i = 4, a = 15:  drop none, front = (2, 5),  dp = 20, deque = [(2, 5), (3, 13), (4, 20)]
i = 5, a = 0:   drop 2,    front = (3, 13), dp = 13, answer = 43 - 13 = 30
```

Negative-value example for `n = 4, k = 2, a = [-5, 7, -12]` (`totalSum = -10`):

```text
init: deque = [(0, 0)]
i = 1, a = -5:  drop none, front = (0, 0),   dp = -5,  pop (0, 0), deque = [(1, -5)]
i = 2, a = 7:   drop none, front = (1, -5),  dp = 2,   deque = [(1, -5), (2, 2)]
i = 3, a = -12: drop none, front = (1, -5),  dp = -17, pop (2, 2), (1, -5), deque = [(3, -17)]
i = 4, a = 0:   drop none, front = (3, -17), dp = -17, answer = -10 - (-17) = 7
```

Clearing negative fields `1` and `3` leaves field `2` untouched for a sum of `7`.

## Code

Compiler settings, buffer sizes, and the 128-bit integer type prepare fixed memory before execution.

```nim
{.push checks: off.}
{.passC: "-O3".}

type
  BigInt = object
    high: int64
    low: uint64

const
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  maxFields = 1005
  firstDigitCode = 48
  lowMask = 0xFFFF_FFFF'u64
  zeroBig = BigInt(high: 0'i64, low: 0'u64)
```

Using `maxFields = 1005` covers `n <= 1000` with no heap allocation. `flushMargin = 64` leaves room for a 41-byte signed 128-bit output line.

These helpers implement exact two's-complement 128-bit addition, subtraction, comparison, and decimal digit accumulation.

```nim
proc addBig(left, right: BigInt): BigInt =
  let lowSum = left.low + right.low
  let carry = if lowSum < left.low: 1'i64 else: 0'i64
  BigInt(high: left.high + right.high + carry, low: lowSum)

proc subBig(left, right: BigInt): BigInt =
  let lowDiff = left.low - right.low
  let borrow = if left.low < right.low: 1'i64 else: 0'i64
  BigInt(high: left.high - right.high - borrow, low: lowDiff)

proc lessBig(left, right: BigInt): bool =
  left.high < right.high or (left.high == right.high and left.low < right.low)

proc mulTenAdd(target: var BigInt, digit: uint64) =
  let loLow = target.low and lowMask
  let loHigh = target.low shr 32
  let lowProd = loLow * 10'u64 + digit
  let midProd = loHigh * 10'u64 + (lowProd shr 32)
  let newLow = (midProd shl 32) or (lowProd and lowMask)
  let carry = midProd shr 32
  target.low = newLow
  target.high = target.high * 10'i64 + int64(carry)
```

Splitting `target.low` into two 32-bit halves prevents overflow inside `mulTenAdd`. Each operation takes `O(1)` time.

The input scanner reads stdin in 256 KiB chunks and parses signed decimal integers directly from bytes.

```nim
proc readNextBig(parsed: var BigInt): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var isNeg = false
  if ch == '-':
    isNeg = true
    if not nextByte(ch):
      return false
  elif ch == '+':
    if not nextByte(ch):
      return false
  var acc = zeroBig
  while ch >= '0' and ch <= '9':
    mulTenAdd(acc, uint64(ord(ch) - firstDigitCode))
    if not nextByte(ch):
      break
  if isNeg:
    parsed = subBig(zeroBig, acc)
  else:
    parsed = acc
  return true
```

Checking `if ch > ' '` skips spaces, tabs, carriage returns, and blank lines with no string allocations. Reading `'-'` explicitly preserves negative field values and handles EOF with no trailing newline.

The output writer converts a signed `BigInt` into decimal digits inside the 256 KiB buffer and flushes before overflow.

```nim
proc writeBig(value: BigInt) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  var mag = value
  if value.high < 0'i64:
    outputBuf[outputPos] = '-'
    inc outputPos
    mag = subBig(zeroBig, value)
  if mag.high == 0'i64 and mag.low == 0'u64:
    outputBuf[outputPos] = '0'
    inc outputPos
    outputBuf[outputPos] = '\n'
    inc outputPos
    return
  var limbs: array[4, uint64]
  let highBits = uint64(mag.high)
  limbs[3] = highBits shr 32
  limbs[2] = highBits and lowMask
  limbs[1] = mag.low shr 32
  limbs[0] = mag.low and lowMask
  var revDigits: array[44, char]
  var digitCount = 0
  while limbs[3] != 0'u64 or limbs[2] != 0'u64 or limbs[1] != 0'u64 or limbs[0] != 0'u64:
    var rem = 0'u64
    for idx in countdown(3, 0):
      let cur = (rem shl 32) or limbs[idx]
      let quot = cur div 10'u64
      limbs[idx] = quot
      rem = cur - quot * 10'u64
    revDigits[digitCount] = char(firstDigitCode + int(rem))
    inc digitCount
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos
```

Repeated division across four 32-bit limbs fits every intermediate value inside unsigned 64-bit math. Handling zero and negative values directly avoids leading zeros or double signs.

The solver runs the monotonic deque pass over fields `1` through `fieldCount` and writes `totalSum - bestCost`.

```nim
proc solveCase(fieldCount, maxStep: int) =
  var head = 0
  var tail = 1
  dequeIdx[0] = 0
  dequeVal[0] = zeroBig
  var totalSum = zeroBig
  var fieldValue = zeroBig
  for fieldIdx in 1 .. fieldCount:
    let minPrev = fieldIdx - maxStep
    while head < tail and dequeIdx[head] < minPrev:
      inc head
    if fieldIdx < fieldCount:
      if not readNextBig(fieldValue):
        fieldValue = zeroBig
      totalSum = addBig(totalSum, fieldValue)
    else:
      fieldValue = zeroBig
    let bestCost = addBig(dequeVal[head], fieldValue)
    if fieldIdx == fieldCount:
      writeBig(subBig(totalSum, bestCost))
    else:
      while head < tail and not lessBig(dequeVal[tail - 1], bestCost):
        dec tail
      dequeIdx[tail] = fieldIdx
      dequeVal[tail] = bestCost
      inc tail
```

Dropping stale fronts keeps only indices in `[fieldIdx - maxStep, fieldIdx - 1]`. Popping worse-or-equal backs keeps `dequeVal` strictly increasing, so each element moves at most twice in `O(fieldCount)` total time.

The driver processes every test case until EOF and flushes remaining output bytes once.

```nim
proc main() =
  var countBig = zeroBig
  var stepBig = zeroBig
  while readNextBig(countBig):
    if not readNextBig(stepBig):
      break
    solveCase(int(countBig.low), int(stepBig.low))
  flushOutput()

main()
```

Each call resets `head`, `tail`, and `totalSum`, so no state leaks between test cases.

## Complexity

Let `n` be the field count of a test case, `T` be the number of test cases, and `B` be the total input bytes.

This table lists time and space cost per phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(B)` | `O(1)` (`256 KiB` buffer) |
| Monotonic deque DP | `O(n)` per test case | `O(n)` (fixed array for `n <= 1000`) |
| Format and flush output | `O(T)` (up to 41 bytes per case) | `O(1)` (`256 KiB` buffer) |
| Total | `O(B + sum(n))` | `O(1)` fixed memory |

Scanning the previous `k` fields without a deque takes `O(n * k)` time, and checking subsets takes `O(2^n)`. This streaming deque pass matches the cost of reading the input with fixed memory.
