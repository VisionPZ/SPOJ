# NONDEC — Non-Decreasing Numbers (SPOJ)

<https://www.spoj.com/problems/NONDEC/>

## Problem

Given positive integers `A`, `B`, `C`, and `D`, choose `X` in `[A, B]` and `Y` in `[C, D]`. Count pairs making `X + Y` non-decreasing.

A non-decreasing integer has every digit at least as large as the digit before it. Each input holds `t <= 1000` test cases with bounds up to `1000` digits.

Print each count modulo `98765431`. Count repeated strings once per pair, so `1 11 1 11` counts `111` twice and outputs `56`.

## Idea

Every positive non-decreasing integer uses only digits `1` through `9`. Any `0` follows a nonzero digit and breaks the non-decreasing order.

A concatenation `X + Y` qualifies when both parts are non-decreasing and `lastDigit(X) <= firstDigit(Y)`. That splits the count into two histograms over digits `1..9`.

- `leftLast[e]` counts non-decreasing `X` in `[A, B]` ending with digit `e`.
- `rightFirst[s]` counts non-decreasing `Y` in `[C, D]` starting with digit `s`.

The table shows both histograms and their product for `1 11 1 11`.

| Digit `d` | `leftLast[d]` | `rightFirst[d]` | Suffix sum of `rightFirst[d..9]` | Contribution |
| --- | --- | --- | --- | --- |
| `1` | `2` | `2` | `10` | `20` |
| `2` | `1` | `1` | `8` | `8` |
| `3` | `1` | `1` | `7` | `7` |
| `4` | `1` | `1` | `6` | `6` |
| `5` | `1` | `1` | `5` | `5` |
| `6` | `1` | `1` | `4` | `4` |
| `7` | `1` | `1` | `3` | `3` |
| `8` | `1` | `1` | `2` | `2` |
| `9` | `1` | `1` | `1` | `1` |

Adding the contribution column gives `20 + 36 = 56`, matching the sample output.

## Why It Works

Stars and bars counts non-decreasing suffixes of any length. A length-`m` non-decreasing suffix starting at `d` chooses `m - 1` digits from `d..9`, giving `C(m - 1 + 9 - d, 9 - d)`.

To count integers up to a bound `N` of length `L`, split by length:

1. For lengths below `L`, the hockey-stick identity gives `C(L + d - 2, d)` ending with `d`. It gives `C(L + 8 - d, 10 - d)` starting with `d`.
2. For length `L`, walk the tight prefix of `N` and track `prevDigit`. For each `d` in `prevDigit ..< N[i]`, add the suffix binomial counts directly.
3. If `N` itself is non-decreasing and inclusive, add `1` to `firstCounts[N[0]]` and `lastCounts[N[L - 1]]`.

For `[A, B]`, subtract the exclusive count of `A` from the inclusive count of `B`. Repeat for `[C, D]`, avoiding any big-integer subtraction.

Because `prevDigit` never decreases along the tight prefix, all `prevDigit ..< curDigit` loops visit at most `9` values total per bound. Each bound runs in linear time in its digits.

Pascal entries stay in `int32` modulo `98765431`. Products stay in `int64` because `98765430^2` is below `10^16`, well under `2^63 - 1`.

## Code

The Pascal table grows on demand modulo `98765431` with stride `10`:

```nim
proc ensureBinom(maxRow: int) =
  if maxRow < binomRows:
    return
  var targetRows = binomRows * 2
  if targetRows < maxRow + 1:
    targetRows = maxRow + 1
  if targetRows < 1032:
    targetRows = 1032
  let oldRows = binomRows
  binomFlat.setLen(targetRows * Stride)
  for row in oldRows ..< targetRows:
    let baseIdx = row * Stride
    binomFlat[baseIdx] = 1'i32
    var upperCol = Stride - 1
    if row < upperCol:
      upperCol = row
    for col in 1 .. upperCol:
      let prevIdx = baseIdx - Stride
      var total = binomFlat[prevIdx + col - 1] + binomFlat[prevIdx + col]
      if total >= Mod32:
        total -= Mod32
      binomFlat[baseIdx + col] = total
  binomRows = targetRows
```

`countNonDecreasing` fills both histograms for one bound using `includeSelf` to separate lower and upper endpoints:

```nim
proc countNonDecreasing(includeSelf: bool, firstCounts, lastCounts: var DigitCounts) =
  for digit in 1 .. 9:
    firstCounts[digit] = 0'i64
    lastCounts[digit] = 0'i64
  let length = digitsBuf.len
  if length == 1 and digitsBuf[0] == 0'u8:
    return
  ensureBinom(length + 8)
  for digit in 1 .. 9:
    lastCounts[digit] = getBinom(length + digit - 2, digit)
    firstCounts[digit] = getBinom(length + 8 - digit, 10 - digit)
  let firstDigit = int(digitsBuf[0])
  var prevDigit = 1
  var validSelf = true
  for i in 0 ..< length:
    let curDigit = int(digitsBuf[i])
    if curDigit < prevDigit:
      validSelf = false
      break
    let remaining = length - 1 - i
    for digit in prevDigit ..< curDigit:
      let waysFirst = getBinom(remaining + 9 - digit, 9 - digit)
      if i == 0:
        addMod(firstCounts[digit], waysFirst)
      else:
        addMod(firstCounts[firstDigit], waysFirst)
      if remaining == 0:
        addMod(lastCounts[digit], 1'i64)
      else:
        let baseRow = remaining - 1
        for endDigit in digit .. 9:
          let span = endDigit - digit
          addMod(lastCounts[endDigit], getBinom(baseRow + span, span))
    prevDigit = curDigit
  if includeSelf and validSelf:
    addMod(firstCounts[firstDigit], 1'i64)
    addMod(lastCounts[int(digitsBuf[length - 1])], 1'i64)
```

The query loop combines both range histograms with a reverse suffix sum:

```nim
    var suffixRight = 0'i64
    var answer = 0'i64
    for digit in countdown(9, 1):
      addMod(suffixRight, rightFirst[digit])
      answer = (answer + leftLast[digit] * suffixRight) mod ModVal
    appendAnswer(answer)
```

## Complexity

Let `S` be the total input digits across all `t` cases, and let `L` be the maximum digit length (`L <= 1000`).

- **Time:** `O(L + S)` — Pascal setup takes `O(10 * L)`, and each bound scans its digits once.
- **Space:** `O(L + B)` — one binomial table of size `O(10 * L)` plus fixed `256 KiB` I/O buffers `B`.
