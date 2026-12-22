# PERIOD3 — Periodic function, trip 3 (SPOJ)

<https://www.spoj.com/problems/PERIOD3/>

## Problem

A function sums several periodic functions, each with an integer period of at most N. The input gives its first N² values and N² query positions. Find the value of the function at each query position.

Line one holds N. Line two holds the N² starting values y(0) through y(N² − 1). Line three holds the N² query positions x. Print the N² answers on one line, separated by spaces.

| item | bound |
|---|---|
| N | below 51 |
| known values | N² (0-indexed) |
| queries | N² |
| value size | abs(y) below 10⁹ |
| query range | 0 < x < 10⁹ (sample includes 10⁹) |
| output size | fits in a signed 32-bit integer |
| judge limit | 1 s to 10 s, 1536 MB, 50000 B source |

Sample input and output:

```
3
15 3 17 2 16 4 15 3 17
10 100 1000 10000 100000 1000000 10000000 100000000 1000000000
```

```
16 16 16 16 16 16 16 16 16
```

Every query position in the sample produces 16.

## Idea

Split the combined signal into pure period tables, like separating a chord into single notes.

Every period m up to N contributes a reversed cyclotomic polynomial (the factor of 1 − zᵐ shared by no smaller period). Partial fractions break the generating function into one repeating table per period. Running the split modulo two primes near 10⁹ and combining with the Chinese Remainder Theorem (CRT) recovers exact signed answers without 128-bit math. A naive linear system over all N(N+1)/2 unknowns would take much more work than this polynomial split.

The program builds each period table once, then answers every query in N lookups.

## Why It Works

1. A function with period m repeats every m steps, so multiplying its power series by 1 − zᵐ cancels all terms past degree m − 1.
2. The reversed cyclotomic polynomials `q_m(z)` satisfy `∏_{d | m} q_d(z) = 1 − zᵐ`, and they are pairwise coprime over primes above N.
3. Their product `fullPoly = ∏_{m=1}^{N} q_m(z)` of degree D kills every periodic term up to period N.
4. Therefore `numeratorPoly = (y[0..D−1] · fullPoly) mod zᴰ` holds the exact numerator of the generating function.
5. By the product rule, `fullDeriv ≡ q_m' · (fullPoly / q_m) (mod q_m)`, so folding modulo zᵐ − 1 isolates each period numerator `partNum`.
6. Multiplying `partNum` by `(1 − zᵐ) / q_m` yields a table of length m whose values repeat every m positions.
7. Two primes `1000000007` and `1000000009` cover signed integers past ±5 × 10¹⁷, well beyond signed 32-bit bounds.

The table below lists each symbol used in the decomposition.

| term | meaning |
|---|---|
| `cyclotomics[periodVal]` | reversed cyclotomic factor `q_m(z)` |
| `fullPoly` | product of all `q_m(z)` with degree `totalDegree` |
| `numeratorPoly` | numerator `(y · fullPoly) mod zᴰ` |
| `fullDeriv` | formal derivative of `fullPoly` |
| `partNum` | partial-fraction numerator modulo `q_m(z)` |
| `components[periodVal]` | length-m repeating table for period m |

Here is the trace for the sample with N = 3, where `totalDegree = 4`.

| quantity | value |
|---|---|
| `q_1, q_2, q_3` | `[1, -1]`, `[1, 1]`, `[1, 1, 1]` |
| `fullPoly` | `[1, 1, 0, -1, -1]` |
| `numeratorPoly` | `[15, 18, 20, 4]` |
| `fullDeriv` | `[1, 0, -3, -4]` |
| period 1 table (mod 10⁹+7) | `[-499999994]` (represents 19/2) |
| period 2 table (mod 10⁹+7) | `[-499999997, 499999997]` (represents 13/2, −13/2) |
| period 3 table (mod 10⁹+7) | `[-1, 0, 1]` |

At query x = 10, the residues modulo 1, 2, and 3 are 0, 0, and 1. Summing `-499999994 + (-499999997) + 0` modulo `1000000007` equals 16. The fractional halves cancel out automatically when the terms combine.

## Code

**Bulk input and signed integer scanner.** Reads stdin once in 64 KiB chunks and parses signed numbers without allocating tokens.

```nim
proc readAllInput(): string =
  var buffer = newString(inputChunkBytes)
  var collected = newStringOfCap(inputChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr buffer[0], inputChunkBytes)
    if bytesRead <= 0:
      break
    let prevLen = collected.len
    collected.setLen(prevLen + bytesRead)
    copyMem(addr collected[prevLen], addr buffer[0], bytesRead)
  result = collected

proc nextInt64(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let ch = inputData[scanPos]
    if (ch >= '0' and ch <= '9') or ch == '-':
      break
    inc(scanPos)
  var isNegative = false
  if scanPos < totalLen and inputData[scanPos] == '-':
    isNegative = true
    inc(scanPos)
  var parsedValue = 0'i64
  while scanPos < totalLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    parsedValue = parsedValue * 10'i64 + int64(int(ch) - firstDigitValue)
    inc(scanPos)
  if isNegative:
    result = -parsedValue
  else:
    result = parsedValue
```

`scanPos` advances through `inputData` in one linear pass.
The sign branch keeps negative values in line two intact.
Total cost is linear in the input byte count.

**Cyclotomic factors and numerator.** Builds each reversed factor directly by dividing `1 − zᵐ` by smaller factors, then forms `fullPoly` and `numeratorPoly`.

```nim
  var cyclotomics = newSeq[seq[int64]](periodLimit + 1)
  for periodVal in 1 .. periodLimit:
    var divProduct: seq[int64] = @[1'i64]
    for factorVal in 1 ..< periodVal:
      if (periodVal mod factorVal) == 0:
        divProduct = polyMul(divProduct, cyclotomics[factorVal], modulus)
    var oneMinusPower = newSeq[int64](periodVal + 1)
    oneMinusPower[0] = 1'i64
    oneMinusPower[periodVal] = modulus - 1'i64
    let cycloStep = polyDivMod(oneMinusPower, divProduct, modulus)
    cyclotomics[periodVal] = cycloStep.quotient

  var fullPoly: seq[int64] = @[1'i64]
  for periodVal in 1 .. periodLimit:
    fullPoly = polyMul(fullPoly, cyclotomics[periodVal], modulus)
  let totalDegree = fullPoly.len - 1
```

Because `1 − zᵐ` already puts the constant term at index 0, no reversal step is needed.
For N = 50, `totalDegree` is 774, well below N² = 2500.
Every product stays below 2⁶² inside signed 64-bit integers.

**Partial-fraction period recovery.** Folds `numeratorPoly` and `fullDeriv` modulo `zᵐ − 1`, inverts modulo `q_m`, and expands each piece to length m.

```nim
    var foldedNum = newSeq[int64](periodVal)
    var foldedDeriv = newSeq[int64](periodVal)
    var blockStart = 0
    while blockStart < totalDegree:
      let blockEnd = if blockStart + periodVal < totalDegree: blockStart + periodVal else: totalDegree
      let spanLen = blockEnd - blockStart
      for offsetIdx in 0 ..< spanLen:
        var sumNum = foldedNum[offsetIdx] + numeratorPoly[blockStart + offsetIdx]
        if sumNum >= modulus:
          sumNum -= modulus
        foldedNum[offsetIdx] = sumNum
        var sumDeriv = foldedDeriv[offsetIdx] + fullDeriv[blockStart + offsetIdx]
        if sumDeriv >= modulus:
          sumDeriv -= modulus
        foldedDeriv[offsetIdx] = sumDeriv
      blockStart += periodVal

    let remNum = polyMod(foldedNum, cyclo, modulus)
    let remDeriv = polyMod(foldedDeriv, cyclo, modulus)
    var cycloDeriv = newSeq[int64](cycloDegree)
    for idx in 1 .. cycloDegree:
      cycloDeriv[idx - 1] = (cyclo[idx] * int64(idx)) mod modulus
    trimPoly(cycloDeriv)

    let invDeriv = polyInvMod(remDeriv, cyclo, modulus)
    let scaledNum = polyMod(polyMul(remNum, cycloDeriv, modulus), cyclo, modulus)
    let partNum = polyMod(polyMul(scaledNum, invDeriv, modulus), cyclo, modulus)

    var oneMinusPower = newSeq[int64](periodVal + 1)
    oneMinusPower[0] = 1'i64
    oneMinusPower[periodVal] = modulus - 1'i64
    let repeatStep = polyDivMod(oneMinusPower, cyclo, modulus)
    var table = polyMul(partNum, repeatStep.quotient, modulus)
    table.setLen(periodVal)
    components[periodVal] = table
```

Folding reduces a degree-D division to a degree-m division before touching `polyMod`.
`polyInvMod` uses the extended Euclidean algorithm modulo `cyclo`, which always succeeds because `cyclo` and `remDeriv` are coprime.
Padding `table` to length `periodVal` allows direct indexing by `posVal mod periodVal`.

**CRT query answering and buffered output.** Sums both modular tables per query, lifts the pair to signed 64-bit, and flushes output in 256 KiB blocks.

```nim
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for queryIdx in 0 ..< sampleCount:
    let posVal = queryPositions[queryIdx]
    var sumFirst = 0'i64
    var sumSecond = 0'i64
    for periodVal in 1 .. periodLimit:
      let residueIdx = int(posVal mod int64(periodVal))
      sumFirst += componentsFirst[periodVal][residueIdx]
      sumSecond += componentsSecond[periodVal][residueIdx]
    let remFirst = sumFirst mod primeFirst
    let remSecond = sumSecond mod primeSecond
    var diffVal = remSecond - remFirst
    if diffVal < 0'i64:
      diffVal += primeSecond
    let liftCoeff = (diffVal * invPrimeFirstModSecond) mod primeSecond
    var answerValue = remFirst + liftCoeff * primeFirst
    if answerValue > halfPrimeProduct:
      answerValue -= primeProduct
    outputBuffer.add($answerValue)
    if queryIdx + 1 == sampleCount:
      outputBuffer.add('\n')
    else:
      outputBuffer.add(' ')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

Summing 50 values stays below 5.1 × 10¹⁰, so one remainder per query suffices.
Centering around `halfPrimeProduct` restores negative values cleanly.
Block flushing avoids per-number stream calls.

## Complexity

Let D be the degree of `fullPoly`, which equals `∑_{m=1}^{N} φ(m)` (about 0.3 N², so D = 774 at N = 50). The table below summarizes the cost of each phase.

| phase | time | space |
|---|---|---|
| read and parse input | O(input bytes) | O(input bytes + N²) |
| build `cyclotomics`, `fullPoly`, `numeratorPoly` | O(D²) | O(D) |
| recover all period tables | O(N · D + ∑ φ(m)²) | O(D + N²) |
| answer N² queries and write output | O(N³) | O(N²) |

Running the decomposition twice for two primes keeps the total time at O(N³) and space at O(N²). A direct Gaussian elimination over the N(N+1)/2 periodic entries would require O(N⁶) operations.
