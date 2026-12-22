# DCEPC604 — Unlock it ! Part 2 (SPOJ)

https://www.spoj.com/problems/DCEPC604/

## Problem

Each test case gives a non-negative integer `N` and asks for the largest value of `a^b mod 10^9`. The positive integers `a` and `b` must have greatest common divisor `F(N)` and stay at most `5 * F(N)`. The pair may satisfy `a = b`.

- Input: first line `T` (`T <= 10`), then `T` lines each containing `N` (`0 <= N <= 10^6`).
- Output: one line per test case with the maximum value of `a^b mod 10^9`.

The recurrence for `F(N)` uses `Fac(n)`, the count of trailing zeroes in `n!`, and `Fact(n) = (Fac(n) mod 25) + 1`:

| Case | Formula |
| --- | --- |
| `n = 0, 1, 2` | `F(n) = 1` |
| `3 <= n <= 10` | product of all odd primes at most `n` |
| `n > 10` | `4^Fact(n) * F(floor(n / 5)) * F(floor(n / 10))` |

This table summarizes the input bounds and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | `<= 10` |
| Input integer `N` | `0 <= N <= 10^6` |
| Modulus | `10^9` |
| Time limit | `0.100 s` |
| Memory limit | `1536 MB` |
| Source cap | `50000 B` |

The judge checks exact output bytes for this sample.

Sample input:

```text
1
2
```

Sample output:

```text
1024
```

For `N = 2`, `F(2) = 1`, and the coprime pair `(4, 5)` gives `4^5 mod 10^9 = 1024`.

## Idea

Think of `10^9` as a padlock with two dials, one for factor `2` and one for factor `5`. For any `N > 10`, `F(N)` already carries factor `4`, and once it also carries factor `5`, every power `a^b` turns the padlock straight to `0`. Only a small set of `N` values (`N <= 124`) avoid factor `5`, so the program evaluates exact `F(N)` there and checks all 19 coprime multiplier pairs `(x, y)` with `1 <= x, y <= 5`.

A naive search that builds `F(N)` as a huge integer for `N = 10^6` overflows fixed integers and wastes time multiplying thousands of bits. This program checks factor `5` along the short division chain `N -> floor(N / 5)` and `floor(N / 10)` in `O(log N)` steps. Each valid case then runs at most 19 calls to binary modular exponentiation.

Because the modulus folds large powers, `(4 * F(N), 5 * F(N))` does not always win; testing every coprime pair finds the true maximum.

## Why It Works

1. Any pair `(a, b)` with `gcd(a, b) = F(N)` and `1 <= a, b <= 5 * F(N)` has the form `(x * F(N), y * F(N))` where `1 <= x, y <= 5` and `gcd(x, y) = 1`.
2. For `N > 10`, `Fact(N) = (Fac(N) mod 25) + 1 >= 1`, so `F(N)` is always divisible by `4 = 2^2` and satisfies `F(N) >= 64`.
3. If `F(N)` is also divisible by `5`, then both `a = x * F(N)` and `b = y * F(N)` carry factors `2^2` and `5`, and `b >= F(N) >= 64 >= 9`. Thus `2^9 * 5^9 = 10^9` divides `a^b`, so `a^b mod 10^9 = 0` for every legal pair.
4. Tracing `hasFactorFive(n)` shows that `v_5(F(n)) = 0` only on `[0, 4]`, `[11, 24]`, and `[110, 124]`. The largest such value is `F(124) = 50,331,648`, so `5 * F(124) = 251,658,240` fits easily in `int64`.
5. Modular multiplication squares values below `10^9`, so every intermediate product stays below `10^18`, safely inside signed 64-bit integers.

This table lists each term in the reduction.

| Term | Meaning |
| --- | --- |
| `Fac(n)` | Legendre sum `floor(n / 5) + floor(n / 25) + ...` |
| `Fact(n)` | Exponent `(Fac(n) mod 25) + 1` in `[1, 25]` |
| `x, y` | Coprime multipliers in `[1, 5]`, including `(1, 1)` |
| `a, b` | Legal pair `x * F(N)` and `y * F(N)` |
| `10^9` | Modulus `2^9 * 5^9`, forcing `0` once `F(N)` holds `2` and `5` |

The reduction replaces arbitrary-precision arithmetic with exact 64-bit modular arithmetic.

Worked example (`N = 11`, where `a = b` wins):

- `Fac(11) = floor(11 / 5) = 2`, so `Fact(11) = (2 mod 25) + 1 = 3`.
- `F(11) = 4^3 * F(2) * F(1) = 64 * 1 * 1 = 64`.
- `F(11)` has no factor of `5`, so the program tests all 19 coprime pairs `(x, y)` in `[1, 5]`.
- Pair `(4, 5)` gives `256^320 mod 10^9 = 549246976`.
- Pair `(5, 4)` gives `320^256 mod 10^9 = 0`.
- Pair `(1, 1)` gives `64^64 mod 10^9 = 990306816`, which is the maximum across all 19 pairs.

For `N = 2`, `F(2) = 1`, and checking all 19 pairs produces `4^5 mod 10^9 = 1024`.

## Code

Input parsing reads all lines into one buffer and scans unsigned integers by index.

```nim
proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int): bool =
  let totalLength = inputData.len
  while scanPos < totalLength and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  if scanPos >= totalLength:
    return false
  var accumulated = 0
  while scanPos < totalLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    accumulated = accumulated * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  parsedValue = accumulated
  result = true
```

Role: non-allocating digit scanner over the buffered input string. It skips blank lines, spaces, tabs, and CRLF leftovers, handles leading zeros naturally, and stops cleanly at EOF. Its cost is linear in the input byte count.

Factor-5 detection checks whether `F(N)` contains prime factor `5` without computing the giant integer.

```nim
proc hasFactorFive(inputNumber: int): bool =
  if inputNumber <= smallLimit:
    return inputNumber >= fiveDivisor
  if hasFactorFive(inputNumber div fiveDivisor):
    return true
  result = hasFactorFive(inputNumber div tenDivisor)
```

Role: early-exit divisibility test for factor `5`. For `N <= 10`, only `5..10` contain factor `5`. Above `10`, recursion depth is at most `floor(log_5(N)) <= 9`, and the first `true` branch returns right away.

Exact evaluation computes `F(N)` only after confirming it is small and safe from overflow.

```nim
proc trailingZeroCount(inputNumber: int): int =
  var remaining = inputNumber
  var zeroCount = 0
  while remaining >= fiveDivisor:
    remaining = remaining div fiveDivisor
    zeroCount += remaining
  result = zeroCount
```

Role: Legendre trailing-zero counter for `inputNumber!`. Repeatedly dividing by `5` runs in `O(log_5 N)` steps and avoids computing factorials.

```nim
proc computeFunctionValue(inputNumber: int): int64 =
  if inputNumber <= smallLimit:
    return baseFunctionValues[inputNumber]
  let adjustedExponent = (trailingZeroCount(inputNumber) mod cycleLength) + 1
  let leftFactor = computeFunctionValue(inputNumber div fiveDivisor)
  let rightFactor = computeFunctionValue(inputNumber div tenDivisor)
  result = computePowerFour(adjustedExponent) * leftFactor * rightFactor
```

Role: exact recursive evaluator for `F(N)` when `v_5(F(N)) = 0` or `N <= 10`. Here `N <= 124`, so the return value never exceeds `50,331,648` and fits in `int64`.

Modular exponentiation evaluates `baseTerm^exponentTerm mod 10^9` using binary squaring.

```nim
proc modularPower(baseValue: int64, exponentValue: int64): int64 =
  var currentResult = 1'i64
  var currentBase = baseValue mod modulusValue
  var remainingExponent = exponentValue
  while remainingExponent > 0:
    if (remainingExponent and 1'i64) == 1'i64:
      currentResult = (currentResult * currentBase) mod modulusValue
    currentBase = (currentBase * currentBase) mod modulusValue
    remainingExponent = remainingExponent shr 1
  result = currentResult
```

Role: overflow-safe binary exponentiation modulo `10^9`. It runs in `O(log exponentValue)` steps (at most 28 iterations here) and keeps every product under `10^18`.

Case resolution rejects factor-10 cases immediately and tests all coprime pairs otherwise.

```nim
proc solveCase(inputNumber: int): int64 =
  if inputNumber > smallLimit and hasFactorFive(inputNumber):
    return 0'i64
  let factorValue = computeFunctionValue(inputNumber)
  var bestValue = -1'i64
  for leftMultiplier in 1 .. maxMultiplier:
    for rightMultiplier in 1 .. maxMultiplier:
      if computeGcd(leftMultiplier, rightMultiplier) == 1:
        let baseTerm = int64(leftMultiplier) * factorValue
        let exponentTerm = int64(rightMultiplier) * factorValue
        let candidate = modularPower(baseTerm, exponentTerm)
        if candidate > bestValue:
          bestValue = candidate
  result = bestValue
```

Role: per-case solver over all 19 coprime multiplier pairs in `[1, 5] x [1, 5]`. Checking `computeGcd(leftMultiplier, rightMultiplier) == 1` includes `(1, 1)` for `a = b`, and the early return handles every `N` where `10 | F(N)`.

The driver reads stdin into one buffer and flushes output in `256 KiB` blocks.

```nim
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIndex in 0 ..< testCount:
    var inputNumber = 0
    if not readNextInt(inputData, scanPos, inputNumber):
      break
    outputBuffer.add($solveCase(inputNumber))
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Role: block-buffered output writer. Reusing `outputBuffer` with `setLen 0` caps memory at `flushBlockBytes` (`262,144` bytes) and performs a final flush after the loop.

## Complexity

The table below gives time and space by phase for `T` test cases with maximum input `N`.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk input scan | `O(input bytes)` | `O(input bytes)` |
| `hasFactorFive` check per case | `O(log N)` | `O(log N)` call stack |
| `computeFunctionValue` when `v_5 = 0` | `O(1)` (`N <= 124`) | `O(1)` |
| 19 coprime pair evaluations | `O(log(5 * F(124))) = O(1)` | `O(1)` |
| Buffered output write | `O(output bytes)` | `O(1)` (capped at `256 KiB`) |
| Total | `O(T * log N + input bytes + output bytes)` | `O(input bytes + output buffer)` |

With `T <= 10` and `N <= 10^6`, the whole run finishes in a handful of arithmetic operations. A naive big-integer evaluation of `F(N)` would multiply values with thousands of bits and waste both time and memory before reaching the same `0 mod 10^9` result.
