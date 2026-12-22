# MANJFIRE — Manoj and Fire (SPOJ)

https://www.spoj.com/problems/MANJFIRE/

## Problem

Given an upper bound `N` and a list of `Q` positive integers, count pairs `(A, B)` with `1 <= A < B <= N`.
A pair counts when Euclid's division algorithm (repeatedly dividing the larger number by the smaller remainder) produces that exact list of quotients.

Input starts with `T`, the number of test cases.
Each test case has a line with `N` and `Q`, followed by a line with `Q` quotient integers.
Output prints one integer per test case on its own line.

This table lists the problem constraints and judge limits.

| Parameter | Limit |
| --- | --- |
| Test cases `T` | `1` to `10^5` |
| Upper bound `N` | `1` to `10^16` |
| Sequence length `Q` | `1` to `50` |
| Each quotient | `1` to `1000` |
| Product of all quotients | at most `10^12` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The values define a compact per-case problem with tight time.

Sample input:

```
2
10 3
1 3 2
2 1
3
```

Sample output:

```
1
0
```

## Idea

Run Euclid's algorithm backward like rewinding a tape from the final remainder back to the starting pair.
A valid quotient list always rebuilds one smallest coprime pair `(a, b)` (two integers sharing no factor above `1`).
Every matching pair is a positive multiple `(g * a, g * b)` up to `N`, so the count equals `N div b`.

A sequence ending in `1` matches zero pairs because the final nonzero divisor must be strictly smaller than the previous dividend.
The backward loop runs at most `50` steps per case, so each case finishes in `O(Q)` time.
Scanning every pair `(A, B)` up to `N` takes `O(N^2)` work and fails immediately for `N = 10^16`.

That single division replaces a huge search over pairs.

## Why It Works

1. Scaling `(a, b)` by any positive integer `g` multiplies every dividend, divisor, and remainder by `g`, so all quotients stay unchanged.
2. Dividing any valid pair `(A, B)` by `gcd(A, B)` leaves a unique coprime pair `(a, b)` with remainder `0` after step `Q`.
3. Backward steps rebuild `(u_{k-2}, u_{k-1}) = (q_k * u_{k-1} + u_k, u_{k-1})` starting from `(u_{Q-1}, u_Q) = (1, 0)`.
4. At the last step, `r_{Q-2} = q_Q * r_{Q-1}` and `r_{Q-1} < r_{Q-2}` force `q_Q >= 2`; any sequence ending in `1` has zero matches.
5. Because `a < b`, the inequality `1 <= g * a < g * b <= N` holds if and only if `1 <= g <= N div b`.
6. Multiplying `currentVal` near `10^16` by `quotientVal = 1000` can exceed signed 64-bit integers (`9.22 * 10^18`), so the loop guards overflow before multiplying.

This table defines each term in the backward recurrence.

| Term | Meaning |
| --- | --- |
| `limitN` | Upper bound `N` on both `A` and `B` |
| `quotientCount` | Number of quotients `Q` in the sequence |
| `quotients[step]` | Division quotient `q_k` at zero-based step index |
| `currentVal` | Rebuilt dividend `u_{k-1}` at the current backward step |
| `prevVal` | Rebuilt divisor `u_k` from the previous backward step |
| `nextVal` | Next dividend `currentVal * quotientVal + prevVal` |

Each backward step tracks only two integers.

This table traces the sample case `N = 10`, `Q = 3`, quotients `[1, 3, 2]`.

| `step` | `quotientVal` | `prevVal` | `currentVal` | `nextVal` |
| --- | --- | --- | --- | --- |
| `2` | `2` | `0` | `1` | `2` |
| `1` | `3` | `1` | `2` | `7` |
| `0` | `1` | `2` | `7` | `9` |

The trace rebuilds `(a, b) = (7, 9)`, giving `10 div 9 = 1` matching pair.

## Code

Bulk input reads stdin in fixed blocks and scans 64-bit integers without heap allocation.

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

proc readNextInt64(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc: int64 = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10'i64 + int64(ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true
```

`inputBufSize` is `1 shl 18`, so large inputs use few read calls.
Skipping bytes at or below space handles blanks, tabs, and CRLF line endings cleanly.
Each integer parse runs in linear time over its digits.

Buffered output formats each answer into one reusable byte array and flushes at block boundaries.

```nim
proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeInt64Line(value: int64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  if value == 0'i64:
    outputBuf[outputPos] = '0'
    outputBuf[outputPos + 1] = '\n'
    outputPos += 2
    return
  var revDigits: array[24, char]
  var digitCount = 0
  var rem = value
  while rem > 0'i64:
    let quot = rem div 10'i64
    revDigits[digitCount] = char(firstDigitCode + int(rem - quot * 10'i64))
    inc digitCount
    rem = quot
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos
```

`flushMargin` leaves room for a 64-bit integer plus newline before flushing `outputBuf`.
Writing `0` uses a direct fast path because zero answers appear often.
Output cost stays linear in the number of printed digits.

The core solver checks the final quotient rule and rebuilds the smallest valid denominator backward.

```nim
proc countMatchingPairs(limitN: int64, quotientCount: int): int64 =
  if quotientCount <= 0 or quotients[quotientCount - 1] <= 1:
    return 0'i64
  var currentVal: int64 = 1
  var prevVal: int64 = 0
  for step in countdown(quotientCount - 1, 0):
    let quotientVal = int64(quotients[step])
    if (limitN <= maxLimitN and quotientVal <= safeQuotientLimit) or
       (currentVal <= safeMulValue and quotientVal <= maxSafeQuotient):
      let nextVal = currentVal * quotientVal + prevVal
      if nextVal > limitN:
        return 0'i64
      prevVal = currentVal
      currentVal = nextVal
    else:
      if currentVal > (limitN - prevVal) div quotientVal:
        return 0'i64
      let nextVal = currentVal * quotientVal + prevVal
      prevVal = currentVal
      currentVal = nextVal
  result = limitN div currentVal
```

Checking `quotients[quotientCount - 1] <= 1` rejects impossible trailing ones right away.
The fast branch skips integer division when `currentVal * quotientVal + prevVal` cannot overflow `int64`.
The guarded branch uses `(limitN - prevVal) div quotientVal` to avoid wraparound near `10^16` times `1000`.

The driver reads every quotient of each test case, writes its answer, and flushes once at the end.

```nim
proc main() =
  var caseCount: int64 = 0
  if not readNextInt64(caseCount):
    return
  var caseIdx: int64 = 0
  while caseIdx < caseCount:
    var limitN: int64 = 0
    var rawCount: int64 = 0
    if not readNextInt64(limitN):
      break
    if not readNextInt64(rawCount):
      break
    let quotientCount = int(rawCount)
    for pos in 0 ..< quotientCount:
      var val: int64 = 0
      if not readNextInt64(val):
        break
      quotients[pos] = int(val)
    writeInt64Line(countMatchingPairs(limitN, quotientCount))
    inc caseIdx
  flushOutput()

main()
```

Reading all `quotientCount` values before calling `countMatchingPairs` keeps the input stream aligned even when the answer is zero.
The final `flushOutput()` writes any bytes left in `outputBuf` after the last case.
Total driver work is linear in the input byte count.

## Complexity

This table summarizes time and space cost per phase and overall.

| Phase | Time | Space |
| --- | --- | --- |
| Input scan | `O(B_in)` | `O(1)` (`256 KiB` buffer) |
| Backward continuant rebuild | `O(sum Q)` | `O(Q)` (`50` integers) |
| Output formatting | `O(B_out)` | `O(1)` (`256 KiB` buffer) |
| Total | `O(B_in + sum Q + B_out)` | `O(1)` |

Here `B_in` is total input bytes, `B_out` is total output bytes, and `sum Q <= 5 * 10^6`.
Enumerating all pairs `(A, B)` up to `N` would cost `O(N^2 * log N)` per test case.
The backward recurrence solves all `10^5` test cases in constant extra memory.
