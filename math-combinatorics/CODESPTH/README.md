# CODESPTH — Polygon Diagonals (SPOJ)

Problem URL: https://www.spoj.com/problems/CODESPTH/

## Problem

Given a regular polygon with `N` vertices labeled `1` through `N`, count ways to draw `K` non-crossing diagonals. Two diagonals cannot meet at any point strictly inside the polygon. Return each count modulo `1000003`.

The first line holds the test case count `T`. Each of the next `T` lines holds two integers `N` and `K`. Output `T` lines, one answer per test case.

This table lists the input bounds and judge limits.

| Parameter | Value |
| --- | --- |
| `T` (test cases) | `1` to `10000` |
| `N` (polygon vertices) | `4` to `10^9` |
| `K` (diagonals to draw) | `1` to `N` |
| Modulus `primeMod` | `1000003` (prime) |
| Time limit | `1000` ms |
| Memory limit | `1536` MB |
| Source limit | `50000` bytes |

Every test value is non-negative and fits in a signed 32-bit integer, though the code uses 64-bit integers.

Sample input:

```text
3
4 1
5 2
5 3
```

Sample output:

```text
2
5
0
```

## Idea

Counting non-crossing diagonals is like counting ways to slice a convex cake into `K + 1` straight-edged pieces. A closed-form formula (Kirkman-Cayley number) gives that count in constant time per query.

A naive program enumerates sets of diagonals and checks every pair for crossings, which grows exponentially with `N`. Instead, the program precomputes factorials and inverse factorials modulo `1000003` once.

Each query evaluates two binomial coefficients in base `1000003` using Lucas's theorem. It switches among three equal denominators to avoid dividing by zero.

In short, precomputing one table turns every large query into a handful of integer multiplications.

## Why It Works

1. A triangulation of an `N`-gon has exactly `N - 3` non-crossing diagonals. Any query with `K > N - 3` has answer `0`.
2. For `0 <= K <= N - 3`, the Kirkman-Cayley formula counts dissections of a labeled convex `N`-gon into `K + 1` regions: `C(N - 3, K) * C(N + K - 1, K) / (K + 1)`.
3. Because `1000003` is prime and `N + K <= 2 * 10^9 < 1000003^2`, Lucas's theorem evaluates each binomial coefficient in at most two base-`1000003` digits.
4. Direct division by `K + 1` fails when `1000003` divides `K + 1`. Two equivalent factorings move the denominator to `N - 2` or `N + K`.
5. If `1000003` divides both `K + 1` and `N - 2`, then `N + K = (N - 2) + (K + 1) + 1`, which leaves remainder `1` modulo `1000003`. That third branch needs no modular inverse at all.
6. With `factorials` and `inverseFactorials` stored for `0..1000002`, the inverse of any `residueValue` in `1..1000002` is `factorials[residueValue - 1] * inverseFactorials[residueValue] mod primeMod`.

This table summarizes every term used in `countPolygonDiagonals`.

| Term | Role |
| --- | --- |
| `C(sideCount - 3, diagCount)` | First binomial factor in branch 1 and branch 3 |
| `C(sideCount - 2, diagCount + 1)` | Absorbs `1 / (diagCount + 1)` for branch 2 |
| `C(sideCount + diagCount - 1, diagCount)` | Second binomial factor in branch 1 and branch 2 |
| `C(sideCount + diagCount, diagCount + 1)` | Absorbs `1 / (diagCount + 1)` for branch 3 |
| `diagPlusOneMod` | Remainder of `diagCount + 1` mod `primeMod` |
| `sideMinusTwoMod` | Remainder of `sideCount - 2` mod `primeMod` |

These three formulas agree as exact integers before taking the remainder modulo `1000003`.

The table below shows worked examples produced by Python.

| `N` | `K` | `N - 3` | `N + K - 1` | `C(N - 3, K)` | `C(N + K - 1, K)` | `K + 1` | Answer |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `4` | `1` | `1` | `4` | `1` | `4` | `2` | `2` |
| `5` | `2` | `2` | `6` | `1` | `15` | `3` | `5` |
| `6` | `2` | `3` | `7` | `3` | `21` | `3` | `21` |
| `6` | `3` | `3` | `8` | `1` | `56` | `4` | `14` |
| `7` | `2` | `4` | `8` | `6` | `28` | `3` | `56` |

For a small prime demo of branch 3, take `p = 5`, `N = 7`, and `K = 4`. Both `K + 1 = 5` and `N - 2 = 5` are divisible by `5`, while `N + K = 11` gives remainder `1`.

Branch 3 computes `C(4, 4) * C(11, 5) = 462`, which gives `2` modulo `5`. That matches `42 mod 5 = 2`.

## Code

The constants and factorial arrays define the prime modulus, digit offset, block size, and lookup tables.

```nim
const primeMod = 1000003
const primeMod64 = 1000003'i64
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

var factorials = newSeq[int32](primeMod)
var inverseFactorials = newSeq[int32](primeMod)
```

Using `int32` keeps both tables together near 8 MB while values stay below `1000003`.

Binary exponentiation computes the single modular inverse needed to seed `inverseFactorials`.

```nim
proc modPow(baseValue: int64, exponentValue: int64): int64 =
  var powerResult: int64 = 1
  var currentBase = baseValue mod primeMod64
  var remainingExp = exponentValue
  while remainingExp > 0:
    if (remainingExp and 1) != 0:
      powerResult = (powerResult * currentBase) mod primeMod64
    currentBase = (currentBase * currentBase) mod primeMod64
    remainingExp = remainingExp shr 1
  result = powerResult
```

The loop runs at most 20 steps because `primeMod64 - 2` fits in 20 bits.

Table setup fills `factorials` forward and `inverseFactorials` backward in one linear pass each.

```nim
proc buildFactorialTables() =
  factorials[0] = 1
  for idx in 1 .. primeMod - 1:
    factorials[idx] = int32((int64(factorials[idx - 1]) * int64(idx)) mod primeMod64)
  inverseFactorials[primeMod - 1] = int32(modPow(int64(factorials[primeMod - 1]), primeMod64 - 2))
  for idx in countdown(primeMod - 2, 0):
    inverseFactorials[idx] = int32((int64(inverseFactorials[idx + 1]) * int64(idx + 1)) mod primeMod64)
```

Casting to `int64` before each multiplication prevents 32-bit overflow because `primeMod^2` exceeds `2^31`.

`modInverseSmall` returns the inverse of a nonzero residue in constant time with no loop.

```nim
proc modInverseSmall(residueValue: int64): int64 =
  let smallIdx = int(residueValue)
  result = (int64(factorials[smallIdx - 1]) * int64(inverseFactorials[smallIdx])) mod primeMod64
```

Callers pass only values in `1..1000002`, so `smallIdx - 1` never goes negative.

`binomMod` applies Lucas's theorem digit by digit in base `primeMod64`.

```nim
proc binomMod(topValue: int64, pickValue: int64): int64 =
  if pickValue < 0 or pickValue > topValue:
    return 0
  var ways: int64 = 1
  var remTop = topValue
  var remPick = pickValue
  while remPick > 0:
    let topDigit = int(remTop mod primeMod64)
    let pickDigit = int(remPick mod primeMod64)
    if pickDigit > topDigit:
      return 0
    ways = (ways * int64(factorials[topDigit])) mod primeMod64
    ways = (ways * int64(inverseFactorials[pickDigit])) mod primeMod64
    ways = (ways * int64(inverseFactorials[topDigit - pickDigit])) mod primeMod64
    remTop = remTop div primeMod64
    remPick = remPick div primeMod64
  result = ways
```

Stopping when `remPick == 0` skips remaining digits where `C(topDigit, 0) = 1`. Returning `0` whenever `pickDigit > topDigit` avoids negative indexing into `inverseFactorials`.

`countPolygonDiagonals` picks a denominator that is nonzero modulo `primeMod64` and multiplies the two Lucas binomials.

```nim
proc countPolygonDiagonals(sideCount: int64, diagCount: int64): int64 =
  if diagCount == 0:
    return 1
  if diagCount < 0 or diagCount > sideCount - 3:
    return 0
  let diagPlusOneMod = (diagCount + 1) mod primeMod64
  let sideMinusTwoMod = (sideCount - 2) mod primeMod64
  if diagPlusOneMod != 0:
    let firstTerm = (modInverseSmall(diagPlusOneMod) * binomMod(sideCount - 3, diagCount)) mod primeMod64
    result = (firstTerm * binomMod(sideCount + diagCount - 1, diagCount)) mod primeMod64
  elif sideMinusTwoMod != 0:
    let firstTerm = (modInverseSmall(sideMinusTwoMod) * binomMod(sideCount - 2, diagCount + 1)) mod primeMod64
    result = (firstTerm * binomMod(sideCount + diagCount - 1, diagCount)) mod primeMod64
  else:
    result = (binomMod(sideCount - 3, diagCount) * binomMod(sideCount + diagCount, diagCount + 1)) mod primeMod64
```

Branch 3 never divides because both `diagCount + 1` and `sideCount - 2` vanish modulo `primeMod64`, forcing `sideCount + diagCount` to equal `1` modulo `primeMod64`.

Input reading loads stdin once into `inputData`, and `readNextInt` parses non-negative integers by index without splitting tokens.

```nim
proc readAllInput(): string =
  var inputData = newStringOfCap(flushBlockBytes)
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add(lineBuffer)
    inputData.add(' ')
  result = inputData

proc readNextInt(inputData: string, scanPos: var int): int64 =
  let inputLen = inputData.len
  while scanPos < inputLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var parsedValue: int64 = 0
  while scanPos < inputLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + int64(int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = parsedValue
```

Skipping non-digit bytes handles blank lines, tabs, leading zeros, extra spaces, and Windows line endings. Because the problem allows only non-negative numbers, the scanner needs no minus sign branch.

`main` builds the tables once, scans `caseCount` pairs, and flushes `outputBuffer` in 256 KiB blocks.

```nim
proc main() =
  buildFactorialTables()
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = int(readNextInt(inputData, scanPos))
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIndex in 0 .. caseCount - 1:
    let sideCount = readNextInt(inputData, scanPos)
    let diagCount = readNextInt(inputData, scanPos)
    let answerValue = countPolygonDiagonals(sideCount, diagCount)
    outputBuffer.add($answerValue)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
```

Reusing `outputBuffer` with `setLen(0)` bounds output memory to one block while avoiding per-line stream flushes.

## Complexity

Let `P = 1000003` and let `B` be the input byte length. This table breaks down time and space across every phase.

| Phase | Time | Space |
| --- | --- | --- |
| Factorial tables | `O(P)` | `O(P)` (about 8 MB) |
| Input read and scan | `O(B)` | `O(B)` (about 220 KB max) |
| Query evaluation (`T` cases) | `O(T * log_P(N))` | `O(1)` |
| Output buffering | `O(T)` | `O(min(T, 256 KiB))` |
| Total | `O(P + B + T * log_P(N))` | `O(P + B)` |

Because `N + K <= 2 * 10^9 < P^2`, `log_P(N)` is at most `2` steps per query. A naive enumerator checks subsets of `N * (N - 3) / 2` diagonals, which grows exponentially and cannot finish for `N = 10^9`.
