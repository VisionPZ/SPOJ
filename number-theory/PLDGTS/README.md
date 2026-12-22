# PLDGTS — Summing up Last digits (SPOJ)

https://www.spoj.com/problems/PLDGTS/

## Problem

For each integer `x`, let `F(x)` be the last digit of the smallest `x`-digit prime number.
Given `T` ranges `[a, b]`, output the inclusive sum `F(a) + F(a + 1) + ... + F(b)` for each range.

Input starts with `T`, followed by `T` pairs of integers `a` and `b`.
Output one integer sum per line.

This table lists the input bounds and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 1000` |
| Range bounds | `1 <= a <= b <= 1000` |
| Time limit | 21030 ms |
| Source limit | 4096 bytes |
| Memory limit | 1536 MB |

The source limit is tight because the score equals code length.

Sample input:

```
3
647 997
736 823
632 928
```

Sample output:

```
1741
410
1487
```

## Idea

The program keeps a pocket ledger of running totals instead of hunting for primes on every query.
Because `x` never exceeds 1000, every prime past one digit ends in 1, 3, 7, or 9.
That shrinks the 999 values `F(2)` through `F(1000)` to 2 bits each, packed three per character into a 333-character string.

Unpacking builds a prefix-sum array (running totals from 1 to `x`) once at startup.
Each query then returns one subtraction in `O(1)` time.
Searching for 1000-digit primes at runtime would be far slower and need big-integer arithmetic.

Precomputation plus prefix sums turns the whole problem into constant-time table lookups.

## Why It Works

1. The smallest one-digit prime is `2`, so `F(1) = 2` is stored directly at index 1.
2. Every prime with two or more digits is coprime to 10, so its last digit lies in `{1, 3, 7, 9}`.
3. Four values fit in 2 bits (`0 -> 1`, `1 -> 3`, `2 -> 7`, `3 -> 9`).
4. Three 2-bit codes fit in 6 bits, which map cleanly onto one printable Base64 character.
5. Since `999 = 3 * 333`, `PackedLastDigits` encodes `F(2)` through `F(1000)` with zero padding characters.
6. The prefix array satisfies `prefixSums[x] = F(1) + ... + F(x)` with `prefixSums[0] = 0`.
7. Any inclusive range sum equals `prefixSums[rightBound] - prefixSums[leftBound - 1]`.

This table defines the main names in the program.

| Name | Role |
| --- | --- |
| `PackedLastDigits` | 333-character string packing `F(2)` through `F(1000)` at 3 digits per symbol |
| `DigitValues` | Lookup table mapping 2-bit codes `0..3` to `{1, 3, 7, 9}` |
| `prefixSums` | Running totals where `prefixSums[x]` holds the sum of `F(1..x)` |
| `FlushBlockBytes` | Output buffer flush threshold (`1 shl 18` bytes) |

Every symbol decodes without escaping or branching on special characters.

Worked example for `x = 1..7`, where `F(1..7) = [2, 1, 1, 9, 7, 3, 3]`:

```
index x      :  0   1   2   3   4   5   6   7
F(x)         :  -   2   1   1   9   7   3   3
prefixSums[x]:  0   2   3   4  13  20  23  26
```

- Range `[2, 5]`: `prefixSums[5] - prefixSums[1] = 20 - 2 = 18` (`1 + 1 + 9 + 7 = 18`).
- Range `[1, 1]`: `prefixSums[1] - prefixSums[0] = 2 - 0 = 2`.
- Full range `[1, 1000]`: `prefixSums[1000] - prefixSums[0] = 5059`.

## Code

Decoding one printable symbol into a 6-bit integer from `0` to `63`:

```nim
proc decodeCode(symbol: char): int =
  if symbol >= '0' and symbol <= '9':
    return ord(symbol) - ord('0')
  if symbol >= 'A' and symbol <= 'Z':
    return ord(symbol) - ord('A') + 10
  if symbol >= 'a' and symbol <= 'z':
    return ord(symbol) - ord('a') + 36
  if symbol == '+':
    return 62
  return 63
```

Unpacking 333 symbols into `prefixSums[1..1000]` in one linear pass (`digitIndex` ends at 1001, keeping every write inside `0..1000`):

```nim
proc buildPrefixSums() =
  prefixSums[0] = 0
  prefixSums[1] = 2
  var digitIndex = 2
  for charIndex in 0..<PackedLastDigits.len:
    let packedValue = decodeCode(PackedLastDigits[charIndex])
    prefixSums[digitIndex] = prefixSums[digitIndex - 1] + DigitValues[(packedValue shr 4) and 3]
    inc digitIndex
    prefixSums[digitIndex] = prefixSums[digitIndex - 1] + DigitValues[(packedValue shr 2) and 3]
    inc digitIndex
    prefixSums[digitIndex] = prefixSums[digitIndex - 1] + DigitValues[packedValue and 3]
    inc digitIndex
```

Reading all queries from the input buffer, subtracting two prefix totals, and flushing output in blocks:

```nim
proc solve() =
  buildPrefixSums()
  inputData = readAllStdin()
  var testCaseCount = 0
  if not readNextInt(testCaseCount):
    return
  for caseIndex in 1..testCaseCount:
    var leftBound = 0
    var rightBound = 0
    if not readNextInt(leftBound) or not readNextInt(rightBound):
      break
    outputBuffer.add($(prefixSums[rightBound] - prefixSums[leftBound - 1]))
    outputBuffer.add('\n')
    if outputBuffer.len >= FlushBlockBytes:
      flushOutput()
  flushOutput()
```

Each query runs in constant time without touching the input stream again.

## Complexity

Let `M = 1000` be the maximum digit count and `T` be the number of queries.

This table breaks down runtime and memory by phase.

| Phase | Time | Extra Space |
| --- | --- | --- |
| Unpack and build `prefixSums` | `O(M)` | `O(M)` |
| Read stdin and scan `T` pairs | `O(T)` | input buffer |
| Answer `T` queries and buffer output | `O(T)` | `O(FlushBlockBytes)` |
| Total | `O(M + T)` | `O(M)` plus I/O buffers |

Scanning primes up to `10^1000` at runtime would require big-integer primality testing across thousands of candidates.
Precomputing the compact table keeps runtime work strictly linear in `T` and well inside the source limit.
