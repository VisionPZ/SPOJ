# GP1 — GP - Complete the Series v1 (SPOJ)

<https://www.spoj.com/problems/GP1/>

## Problem

Each test case gives the 3rd term, 3rd-last term, and total sum of a geometric series with first term `a` and ratio `r`. Such a series has at least six terms, and the program recovers `n` and prints every term.

Input starts with the test case count, followed by three unsigned integers per case. Output gives the term count on one line and all terms on the next line, separated by spaces.

The statement bounds:

| Item | Bound |
|---|---|
| Test cases | at most 100 |
| Input values | 0 to 2^64 inclusive |
| Series terms | 64-bit unsigned integers |
| Judge limit | 0.136 s, 1536 MB, 10000 B source |

The 64-bit input range drives exact 128-bit arithmetic and root recovery.

The sample case:

```
1
4 64 511
```

```
9
1 2 4 8 16 32 64 128 256
```

The sample series has ratio 2, nine terms, and sum 511.

## Idea

Dividing a stacked pile leaves a tail below one piece; 128-bit Euclidean division yields `quotientFloor = effectiveSum div thirdLast = r^2 + r + 1`. Applying `integerSqrt128` to `4 * quotientFloor - 3 = (2r + 1)^2` recovers `baseRatio` directly.

Ratio recovery costs `O(1)` per test case, while series verification and buffered block streaming cost `O(termCount)`. Trying all 63 root exponents `k` with binary search costs far more work per case.

One quotient and one square root replace a 63-way search.

## Why It Works

Numbered facts prove the trick.

1. The remainder satisfies `0 <= R < thirdLast`, so `quotientFloor = r^2 + r + 1` for `r >= 2` and `termCount >= 3`.
2. `integerSqrt128` solves `4 * quotientFloor - 3 = (2r + 1)^2` for `baseRatio`. Three offset checks cover `n = 3`, `4`, `5`, and higher values.
3. When `third == thirdLast` is non-zero, common ratio 1 applies if `third` divides `divisionSum`. Otherwise `termCount = 5` with `r >= 2`.
4. A 128-bit `UInt128` type handles sums up to `2^64` and `27670116110564327421`. It maps wrapped `seriesSum == 0` inputs to `2^64` or `2^64 - 1`, and maps `(0, 0, seriesSum)` to a zero-ratio series.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `third` | 3rd term, `a * r^2` |
| `thirdLast` | 3rd-last term, `a * r^(n-3)` |
| `effectiveSum` | `seriesSum`, or `2^64 - 1` when wrapped to zero |
| `quotientFloor` | floor of `effectiveSum / thirdLast`, equal to `r^2 + r + 1` |
| `discriminant` | `4 * quotientFloor - 3`, equal to `(2r + 1)^2` |
| `oddRoot` | `integerSqrt128(discriminant)`, equal to `2r + 1` |
| `firstCandidate` | `third / ratioGuess^2`, the candidate first term |

The table shows how one floor quotient determines the ratio.

A script trace for the sample parameters follows:

```
third = 4, thirdLast = 64, seriesSum = 511
effectiveSum = 511
quotientFloor = 7
discriminant = 25
oddRoot = 5
baseRatio = 2
attempt 0: ratioGuess = 1 skipped
attempt 1: ratioGuess = 2, firstCandidate = 1
  step 0: currentTerm = 1, runningSum = 1
  step 1: currentTerm = 2, runningSum = 3
  step 2: currentTerm = 4, runningSum = 7
  step 3: currentTerm = 8, runningSum = 15
  step 4: currentTerm = 16, runningSum = 31
  step 5: currentTerm = 32, runningSum = 63
  step 6: currentTerm = 64, runningSum = 127  <- thirdLast
  step 7: currentTerm = 128, runningSum = 255
  step 8: currentTerm = 256, runningSum = 511
match: termCount = 9, firstTerm = 1, commonRatio = 2
```

The trace lands on term count 9 with first term 1 and ratio 2.

## Code

**Square root.** Binary search finds the exact integer square root of a 128-bit discriminant.

```nim
proc integerSqrt128(value: UInt128): uint64 =
  var lowBound = 0'u64
  var highBound = 0xFFFF_FFFF_FFFF_FFFF'u64
  while lowBound < highBound:
    let midValue = highBound - ((highBound - lowBound) shr 1)
    if compare128(mul64To128(midValue, midValue), value) <= 0:
      lowBound = midValue
    else:
      highBound = midValue - 1'u64
  lowBound
```

At most 64 halvings narrow the 64-bit search range. Full 128-bit multiplication and comparison avoid overflow and rounding traps. Each call costs `O(1)` time.

**Ratio recovery.** The quotient floor yields the odd root, then three nearby ratios are tested against the third term.

```nim
    let ratioDivision = divMod128(effectiveSum, thirdLast)
    let quotientFloor = ratioDivision.quotient
    if compare128(quotientFloor, fromUInt64(7'u64)) >= 0:
      let doubledFloor = add128(quotientFloor, quotientFloor)
      let quadrupledFloor = add128(doubledFloor, doubledFloor)
      let discriminant = sub128(quadrupledFloor, fromUInt64(3'u64))
      let oddRoot = integerSqrt128(discriminant)
      let baseRatio = (oddRoot - 1'u64) div 2'u64
      var candidateRatio = baseRatio - 1'u64
      var attempt = 0
      while attempt < 3:
        let ratioGuess = candidateRatio
        candidateRatio += 1'u64
        attempt += 1
        if ratioGuess < 2'u64:
          continue
        let ratioSquare = mul64To128(ratioGuess, ratioGuess)
        let squareDivision = divMod128(third, ratioSquare)
        if not isZero128(squareDivision.remainder):
          continue
        if squareDivision.quotient.high != 0'u64:
          continue
        let firstCandidate = squareDivision.quotient.low
        if firstCandidate == 0'u64:
          continue
```

The loop tests three candidate ratios around the root estimate. It skips ratios below 2, non-divisors, and zero first terms before verification. This block costs `O(1)` time and space per case.

**Series verification.** Starting from `firstCandidate`, the loop rebuilds terms and checks `thirdLast` plus the sum.

```nim
        var currentTerm = fromUInt64(firstCandidate)
        var runningSum = fromUInt64(0'u64)
        var matchedStep = -1
        var stepIndex = 0
        while stepIndex <= 128:
          if currentTerm.high != 0'u64:
            break
          runningSum = add128(runningSum, currentTerm)
          if compare128(runningSum, effectiveSum) > 0:
            break
          if compare128(currentTerm, thirdLast) == 0:
            matchedStep = stepIndex
          if matchedStep >= 0 and
              matchedStep + 2 == stepIndex and
              compare128(runningSum, effectiveSum) == 0:
            return (uint64(stepIndex + 1), firstCandidate, ratioGuess)
          let nextProduct = mul128By64Checked(currentTerm, ratioGuess)
          if nextProduct.overflow:
            break
          currentTerm = nextProduct.value
          stepIndex += 1
```

The loop visits at most 129 steps starting from index 0. Overflow and excessive sums trigger early exits before invalid matches appear. The cost is `O(termCount)` time per case.

**Buffered output.** When the ratio is 1, one repeated term string is reused and flushed in blocks.

```nim
    if answer.commonRatio == 1'u64:
      let repeatedTerm = " " & $answer.firstTerm
      outputBuffer.add $answer.firstTerm
      if outputBuffer.len >= flushBlockBytes:
        flushOutput(outputBuffer)
      var termIndex = 1'u64
      while termIndex < answer.termCount:
        outputBuffer.add repeatedTerm
        if outputBuffer.len >= flushBlockBytes:
          flushOutput(outputBuffer)
        termIndex += 1
```

The loop runs `termCount - 1` times after the first term. Reusing the precomputed string avoids repeated conversion, and `flushBlockBytes` caps buffer size. The cost is `O(termCount)` time with `O(flushBlockBytes)` buffer space.

## Complexity

Each phase adds one bounded cost over the input or generated terms.

| Phase | Time | Space |
|---|---|---|
| Input scan | `O(input bytes)` | `O(input bytes)` |
| Ratio recovery | `O(1)` per case | `O(1)` |
| Series check | `O(termCount)` per case | `O(1)` |
| Output write | `O(output digits)` | `O(flushBlockBytes)` |

The table separates bounded arithmetic from linear scanning, checking, and output.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(input bytes + output digits)` |
| Space | `O(input bytes + flushBlockBytes)` |

A 63-root binary search per case is far slower than this `O(1)` ratio recovery plus linear output pass.
