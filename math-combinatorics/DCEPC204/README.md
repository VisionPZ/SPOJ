# DCEPC204 — Unlock it ! (SPOJ)

https://www.spoj.com/problems/DCEPC204/

## Problem

For each integer `N`, define `F(N)` recursively using odd primes up to `10` and ceiling divisions above `10`. Find the largest remainder `(a^b) mod 10^9` over positive integers `a, b <= 5 * F(N)` with `gcd(a, b) = F(N)`.

Input starts with test count `T` on the first line. The next `T` lines each contain one non-negative integer `N`. Output prints one integer per line, giving the maximum remainder for each test case.

This table lists the input bounds and judge limits from the statement.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 10` |
| Input integer `N` | `0 <= N <= 10^6` |
| Modulus | `10^9` |
| Pair bounds | `1 <= a, b <= 5 * F(N)` |
| Time limit | `2 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Values of `a` and `b` are multiples of `F(N)` between `1` and `5` times `F(N)`.

Sample input:

```text
1
2
```

Sample output:

```text
1024
```

## Idea

Think of locking two dials on a safe where both dials must be multiples of the same base unit `F(N)`. Because `gcd(a, b) = F(N)` and both values stay at or below `5 * F(N)`, only `19` coprime multiplier pairs exist. Instead of building huge numbers, track `F(N)` modulo `2^9`, `5^9`, and both totients, then recombine with the Chinese Remainder Theorem (CRT).

A direct evaluation of `F(N)` grows exponentially and overflows every fixed-width integer once `N` reaches `21`. Tracking residues and a small value cap keeps every step in 64-bit integers and visits at most `24` recursive states for `N = 10^6`.

## Why It Works

1. Setting `a = baseMult * F(N)` and `b = expMult * F(N)` requires `gcd(baseMult, expMult) = 1` with multipliers in `1..5`.
2. Since `10^9 = 2^9 * 5^9` with `gcd(2^9, 5^9) = 1`, any power `a^b mod 10^9` decomposes into `a^b mod 2^9` and `a^b mod 5^9`.
3. For each prime power `p^9`, if `p` divides `a` and `b >= 9`, the remainder modulo `p^9` equals `0`.
4. If `p` does not divide `a`, Euler's theorem reduces the exponent modulo `phi(p^9)` without changing the remainder.
5. For `N > 10`, `F(N)` multiplies `2^ceil(N/4)` by `F(ceil(N/5))` and `F(ceil(N/10))`, so `F(N) >= 24 >= 9` always holds.
6. The recursive call divides `N` by `5` or `10` at each step, giving at most `9` levels of recursion.
7. Because `ceil(ceil(N/x)/y) = ceil(N/(x*y))`, every reachable argument has the form `ceil(N / (5^i * 10^j))`.

This table defines the modular constants used in the CRT step.

| Term | Value | Role |
| --- | --- | --- |
| `modTwo` | `512` | `2^9`, first prime-power modulus |
| `modFive` | `1953125` | `5^9`, second prime-power modulus |
| `phiTwo` | `256` | `phi(2^9)` for odd-base exponent reduction |
| `phiFive` | `1562500` | `phi(5^9)` for coprime-to-5 exponent reduction |
| `invTwoNineModFiveNine` | `1537323` | Multiplicative inverse of `512` modulo `5^9` |
| `valueCap` | `9` | Exponent threshold where `p^b` reaches `0 mod p^9` |

Combining the two prime-power remainders produces the exact residue modulo `10^9`.

This worked example shows the winning coprime pair and CRT parts for key values of `N`.

| `N` | `F(N)` | Pair `(baseMult, expMult)` | `(a, b)` | `a^b mod 2^9` | `a^b mod 5^9` | Answer |
| --- | --- | --- | --- | --- | --- | --- |
| `2` | `1` | `(4, 5)` | `(4, 5)` | `0` | `1024` | `1024` |
| `3` | `3` | `(4, 5)` | `(12, 15)` | `0` | `367618` | `574586368` |
| `5` | `15` | `(5, 4)` | `(75, 60)` | `465` | `0` | `994140625` |
| `7` | `105` | `(3, 2)` | `(315, 210)` | `89` | `0` | `947265625` |
| `11` | `24` | `(3, 5)` | `(72, 120)` | `0` | `1209651` | `643787776` |
| `13` | `48` | `(3, 4)` | `(144, 192)` | `0` | `837186` | `950055936` |
| `17` | `96` | `(4, 1)` | `(384, 96)` | `0` | `564041` | `959548416` |

Picking `(4, 5)` blindly fails for `N = 5` through `N = 20` because maximizing `a^b` differs from maximizing `(a^b) mod 10^9`.

## Code

Recursive evaluation tracks `F(N)` under all four moduli and caps the size at `9`.

```nim
proc evalFactorState(limitVal: int64): FactorState =
  if limitVal <= 2'i64:
    return makeSmallState(1'i64)
  if limitVal <= 4'i64:
    return makeSmallState(3'i64)
  if limitVal <= 6'i64:
    return makeSmallState(15'i64)
  if limitVal <= 10'i64:
    return makeSmallState(105'i64)
  let slot = int((limitVal * 2654435761'i64) and cacheMask)
  if cacheKey[slot] == limitVal:
    return cacheState[slot]
  let twoExp = (limitVal + 3'i64) div 4'i64
  let fifthState = evalFactorState((limitVal + 4'i64) div 5'i64)
  let tenthState = evalFactorState((limitVal + 9'i64) div 10'i64)
  var combined: FactorState
  combined.remTwo = ((powMod(2'i64, twoExp, modTwo) * fifthState.remTwo) mod modTwo * tenthState.remTwo) mod modTwo
  combined.remFive = ((powMod(2'i64, twoExp, modFive) * fifthState.remFive) mod modFive * tenthState.remFive) mod modFive
  combined.expTwo = ((powMod(2'i64, twoExp, phiTwo) * fifthState.expTwo) mod phiTwo * tenthState.expTwo) mod phiTwo
  combined.expFive = ((powMod(2'i64, twoExp, phiFive) * fifthState.expFive) mod phiFive * tenthState.expFive) mod phiFive
  combined.cappedValue = valueCap
  cacheKey[slot] = limitVal
  cacheState[slot] = combined
  combined
```

The base cases stop at `limitVal <= 10` and return exact values `1, 3, 15, 105`. Ceiling division `(limitVal + d - 1) div d` avoids floats. A direct-mapped cache reuses previously computed states in constant time.

Prime-power evaluation handles divisible bases and merges both remainders with CRT.

```nim
proc powerModBillion(state: FactorState, baseMult, expMult: int64): int64 =
  let cappedExp = expMult * state.cappedValue
  let baseTwo = (baseMult * state.remTwo) mod modTwo
  var partTwo: int64
  if (baseTwo and 1'i64) == 0'i64:
    if cappedExp >= valueCap:
      partTwo = 0'i64
    else:
      partTwo = powMod(baseTwo, expMult * state.remTwo, modTwo)
  else:
    let reducedExpTwo = (expMult * state.expTwo) mod phiTwo
    partTwo = powMod(baseTwo, reducedExpTwo, modTwo)
  let baseFive = (baseMult * state.remFive) mod modFive
  var partFive: int64
  if (baseFive mod 5'i64) == 0'i64:
    if cappedExp >= valueCap:
      partFive = 0'i64
    else:
      partFive = powMod(baseFive, expMult * state.remFive, modFive)
  else:
    let reducedExpFive = (expMult * state.expFive) mod phiFive
    partFive = powMod(baseFive, reducedExpFive, modFive)
  var diffFive = (partFive - partTwo) mod modFive
  if diffFive < 0'i64:
    diffFive = diffFive + modFive
  let liftFactor = (diffFive * invTwoNineModFiveNine) mod modFive
  partTwo + modTwo * liftFactor
```

Divisible bases skip Euler reduction, which fails when the base shares a factor with the modulus. When `cappedExp < 9`, `state.remTwo` equals exact `F(N)`, avoiding any truncation. All products stay below `10^14`, fitting safely in `int64`.

Case solving tests every coprime pair in `1..5` and keeps the maximum remainder.

```nim
proc solveCase(limitVal: int64): int64 =
  let state = evalFactorState(limitVal)
  var bestAnswer = 0'i64
  for baseMult in 1'i64..maxPairMult:
    for expMult in 1'i64..maxPairMult:
      if gcdValue(baseMult, expMult) == 1'i64:
        let candidate = powerModBillion(state, baseMult, expMult)
        if candidate > bestAnswer:
          bestAnswer = candidate
  bestAnswer
```

This loop evaluates all `19` valid pairs in constant time. Checking `gcdValue(baseMult, expMult) == 1` enforces `gcd(a, b) = F(N)`.

Bulk input reading and hand scanning parse integers without per-token allocation.

```nim
proc readAllInput(): string =
  var inputData = ""
  var lineBuf = ""
  while readLine(stdin, lineBuf):
    inputData.add lineBuf
    inputData.add '\n'
  inputData

proc nextInt(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let chCode = int(inputData[scanPos])
    if chCode >= firstDigitValue and chCode <= firstDigitValue + 9:
      break
    inc scanPos
  var parsedVal = 0'i64
  while scanPos < totalLen:
    let chCode = int(inputData[scanPos])
    if chCode < firstDigitValue or chCode > firstDigitValue + 9:
      break
    parsedVal = parsedVal * 10'i64 + int64(chCode - firstDigitValue)
    inc scanPos
  parsedVal
```

Skipping non-digit bytes handles blank lines, tabs, leading spaces, and `CRLF` endings cleanly. Reading all lines once keeps parsing linear in input byte length.

## Complexity

Every phase runs in polylogarithmic time per query with constant memory.

This table breaks down time and space across each phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read and scan input | `O(L)` | `O(L)` |
| Evaluate `F(N)` state | `O(log^2 N * log N)` worst case | `O(1)` fixed cache |
| Check `19` coprime pairs | `O(log M)` | `O(1)` |
| Total per input of length `L` | `O(L + T * log^3 N)` | `O(L)` |

Building `F(N)` as a big integer takes exponential space and time once `N` grows past `100`. Modular CRT reduction finishes in constant cache memory and logarithmic arithmetic steps.
