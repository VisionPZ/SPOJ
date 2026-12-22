# LQDNUMS — LQDNUMBERS (SPOJ)

https://www.spoj.com/problems/LQDNUMS/

## Problem

Write every integer from 1 to `N` into one continuous string of digits, then collapse each run of identical adjacent digits into one digit. Given the final length `M`, find the integer `N` that produced it.

- Input: a single integer `M` with `1 <= M <= 10^18`.
- Output: a single integer `N` followed by a newline.

This table lists the stated constraints and judge limits.

| Item | Value |
| --- | --- |
| Target length `M` | `1 <= M <= 10^18` |
| Source number `N` | `1 <= N <= 10^18` |
| Time limit | 1 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

For `M <= 10^18`, the matching `N` stays at most `65973696186378190`.

Sample input:

```
13
```

Sample output:

```
12
```

## Idea

Think of collapsing runs as keeping every digit and crossing out each digit that matches its left neighbor. Because the final length grows strictly with `N`, binary search finds `N` once we can evaluate the length for any candidate `N`.

The algorithm precomputes full digit-block totals, counts internal and boundary matches in `O(log N)` time, and binary searches the unique digit-length block. Each query evaluates at most 57 candidates with at most 17 loop steps per candidate. Building the string directly would take `O(N log N)` time and terabytes of memory at `M = 10^18`.

Takeaway: count crossed-out adjacent pairs in closed form, then binary search `N`.

## Why It Works

1. Writing `1..N` produces total digits equal to `totalBlockDigits` plus all earlier full digit blocks.
2. Each run of identical digits of length `r` deletes exactly `r - 1` adjacent equal pairs.
3. Every adjacent equal pair sits either inside one integer (`internalPairs`) or across the seam from `y - 1` to `y` (`boundaryPairs`).
4. For `y >= 10`, the last digit of `y - 1` equals the first digit of `y` if and only if `y mod 10 = (firstDigit(y) + 1) mod 10`.
5. For `y = 10^k`, `firstDigit(y) = 1` and `y mod 10 = 0`, so the formula skips `10^k` automatically.
6. For `y = 900`, `y - 1 = 899` ends in `9` and `y` starts with `9`, matching `0 = (9 + 1) mod 10`.
7. Adding any `N >= 2` adds at least one digit to the collapsed string, because all-equal digits imply `N - 1` ends in a smaller digit.
8. Strict monotonicity guarantees binary search returns the unique `N` for every valid length `M`.

This table summarizes each term for a `k`-digit candidate `upperValue` with `k >= 2`.

| Term | Formula | Role |
| --- | --- | --- |
| Full blocks `1..10^(k-1)-1` | `(9(k-1) - 1) * 10^(k-2) + 1` | Collapsed length of all shorter integers |
| Partial block digits | `(upperValue - 10^(k-1) + 1) * k` | Raw digits in `[10^(k-1), upperValue]` |
| `boundaryPairs` | `(firstDigit - 1) * 10^(k-2) + middleDigits + [lastDigit >= needed]` | Matches between `y - 1` and `y` |
| `internalPairs` | Sum over adjacent pairs `(leftPos, leftPos + 1)` | Equal adjacent digits inside one integer |

Every term stays inside signed 64-bit integers because `M <= 10^18` forces `k <= 17`.

This table shows exact values from the simulation script for four sample values of `N`.

| `N` | Raw digits | `internalPairs` | `boundaryPairs` | Collapsed length |
| --- | --- | --- | --- | --- |
| `12` | `15` | `1` | `1` | `13` |
| `90` | `171` | `8` | `9` | `154` |
| `900` | `2592` | `170` | `90` | `2332` |
| `1000` | `2893` | `191` | `99` | `2603` |

For `N = 12`, raw string `123456789101112` loses one internal pair inside `11` and one boundary pair at `11|12`, leaving `1234567891012` of length `13`.

## Code

Precompute powers of ten and collapsed totals at the end of each full digit block.

```nim
proc initTables() =
  powersOfTen[0] = 1'i64
  for digitPos in 1..maxTableDigits:
    powersOfTen[digitPos] = powersOfTen[digitPos - 1] * 10'i64
  blockEndLengths[0] = 0'i64
  blockEndLengths[1] = 9'i64
  for digitCount in 2..maxTableDigits - 1:
    blockEndLengths[digitCount] = (9'i64 * int64(digitCount) - 1'i64) * powersOfTen[digitCount - 1] + 1'i64
```

- Loop runs 18 times for `powersOfTen` and 16 times for `blockEndLengths`.
- `maxTableDigits - 1` keeps every `blockEndLengths` entry inside signed 64-bit range.
- Cost is `O(maxTableDigits)` once at startup.

Compute the exact collapsed length of `1..upperValue` by subtracting boundary and internal matches.

```nim
proc compressedLength(upperValue: int64): int64 =
  if upperValue < 10'i64:
    return upperValue
  var digitCount = 1
  while digitCount < maxTableDigits - 1 and upperValue >= powersOfTen[digitCount]:
    inc(digitCount)
  let blockStart = powersOfTen[digitCount - 1]
  let totalBlockDigits = (upperValue - blockStart + 1'i64) * int64(digitCount)
  let firstDigit = upperValue div blockStart
  let middleDigits = (upperValue mod blockStart) div 10'i64
  let lastDigit = upperValue mod 10'i64
  let neededLastDigit = (firstDigit + 1'i64) mod 10'i64
  var boundaryPairs = (firstDigit - 1'i64) * powersOfTen[digitCount - 2] + middleDigits
  if lastDigit >= neededLastDigit:
    inc(boundaryPairs)
  var internalPairs = 0'i64
  for leftPos in 0..digitCount - 2:
    let suffixPow = powersOfTen[digitCount - 2 - leftPos]
    let suffixValue = upperValue mod suffixPow
    let pairValue = (upperValue div suffixPow) mod 100'i64
    let leftDigit = pairValue div 10'i64
    let rightDigit = pairValue mod 10'i64
    if leftPos == 0:
      internalPairs += (leftDigit - 1'i64) * suffixPow
    else:
      let prefixValue = upperValue div (suffixPow * 100'i64)
      let minPrefix = powersOfTen[leftPos - 1]
      internalPairs += (prefixValue - minPrefix) * 10'i64 * suffixPow + leftDigit * suffixPow
    if rightDigit > leftDigit:
      internalPairs += suffixPow
    elif rightDigit == leftDigit:
      internalPairs += suffixValue + 1'i64
  result = blockEndLengths[digitCount - 1] + totalBlockDigits - boundaryPairs - internalPairs
```

- Outer loop runs `digitCount - 1` times, at most 16 steps for `M <= 10^18`.
- Splitting `leftPos == 0` avoids counting leading zeros as `00` pairs.
- Cost is `O(digitCount)` per call.

Locate the digit-length block and binary search the largest `N` whose collapsed length does not exceed `targetLength`.

```nim
proc solveTargetLength(targetLength: int64): int64 =
  if targetLength <= 9'i64:
    return targetLength
  var digitCount = 2
  while digitCount < maxTableDigits - 1 and blockEndLengths[digitCount] < targetLength:
    inc(digitCount)
  var lowValue = powersOfTen[digitCount - 1]
  var highValue = powersOfTen[digitCount] - 1'i64
  while lowValue < highValue:
    let midValue = lowValue + (highValue - lowValue + 1'i64) div 2'i64
    if compressedLength(midValue) <= targetLength:
      lowValue = midValue
    else:
      highValue = midValue - 1'i64
  result = lowValue
```

- `lowValue + (highValue - lowValue + 1) div 2` rounds up so binary search never stalls.
- Restricting the range to one digit block removes extra iterations across smaller lengths.
- Cost is `O(digitCount^2)` integer operations.

Read stdin into one buffer, scan integers without token allocation, and flush output in 256 KiB blocks.

```nim
proc readNextInt64(inputData: string, scanPos: var int, parsedValue: var int64): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and (ord(inputData[scanPos]) < firstDigitCode or ord(inputData[scanPos]) > lastDigitCode):
    inc(scanPos)
  if scanPos >= dataLen:
    return false
  var accumulator = 0'i64
  while scanPos < dataLen:
    let charCode = ord(inputData[scanPos])
    if charCode < firstDigitCode or charCode > lastDigitCode:
      break
    accumulator = accumulator * 10'i64 + int64(charCode - firstDigitCode)
    inc(scanPos)
  parsedValue = accumulator
  return true
```

- Skips leading spaces, tabs, blank lines, and carriage returns safely because `M` is positive.
- Stops cleanly at EOF without crashing on inputs missing a trailing newline.
- Cost is `O(input bytes)`.

## Complexity

Let `k = O(log M)` be the number of decimal digits in `N` (at most 17 for `M <= 10^18`).

This table breaks down time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Table initialization | `O(k)` | `O(k)` |
| Single `compressedLength` call | `O(k)` | `O(1)` |
| Binary search over `k`-digit block | `O(k^2)` | `O(1)` |
| Input read and buffered output | `O(B)` | `O(B)` |
| Total | `O(log^2 M)` | `O(log M)` |

For `M <= 10^18`, `k <= 17`, so the search finishes in under a thousand integer operations. By contrast, constructing the string explicitly takes `O(M)` time and memory, which is infeasible at `M = 10^18`.

Takeaway: digit-pair counting cuts the problem from `O(M)` to `O(log^2 M)`.
