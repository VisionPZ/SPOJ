# GNUM — Guess number! (SPOJ)

https://www.spoj.com/problems/GNUM/

## Problem

Each query gives two decimal positions `firstPos < secondPos` and an integer `multiplier`. Find a rational number `x` in `(0, 1)`. Multiplying `x` by `multiplier` swaps digits `firstPos` and `secondPos` after the decimal point and keeps all other digits unchanged.

Input starts with `testCount`, followed by `testCount` lines containing `firstPos`, `secondPos`, and `multiplier`. Output prints the reduced numerator and denominator of `x` separated by a space, or `NO SOLUTION` when no valid fraction exists.

This table lists the input bounds and judge limits.

| Item | Limit |
|---|---|
| `testCount` | about 1000 |
| `firstPos`, `secondPos` | `1 <= firstPos < secondPos <= 1000` |
| `multiplier` | `2 <= multiplier <= 10^9` |
| Time / Memory | 1 s / 1536 MB |
| Source cap | 50000 bytes |

Every valid query matches the reduced fraction format of the sample.

Sample input:

```text
1
1 4 13
```

Sample output:

```text
2997 40000
```

## Idea

Checking the swapped digits works like comparing two odometer dials without printing the full thousand-digit number. Only the digit difference `delta` (`1` to `9`) can vary, so testing nine candidates with 64-bit modular arithmetic builds the fraction once. A naive approach creates thousand-digit integers and runs big-integer GCD (greatest common divisor) nine times per query.

Every query checks nine candidates in logarithmic time and prints the winning fraction directly.

## Why It Works

1. Swapping `firstDigit` and `secondDigit` changes `x` by `delta * (10^(-firstPos) - 10^(-secondPos))`, where `delta = secondDigit - firstDigit`. Because `multiplier >= 2` and `firstPos < secondPos`, `delta` lies in `1..9`.
2. Setting `(multiplier - 1) * x` equal to that change yields `x = delta * (10^diffLen - 1) / ((multiplier - 1) * 10^secondPos)`, with `diffLen = secondPos - firstPos`.
3. For `firstPos >= 2`, the product `multiplier * x` stays below `1`. For `firstPos == 1`, checking `multiplier * delta * (10^(secondPos - 1) - 1) < (multiplier - 1) * 10^secondPos` uses only 64-bit integers.
4. Writing `delta = quotInit * (multiplier - 1) + remInit` gives `firstDigit = quotInit` when `remInit > 0`, and `quotInit - 1` when `remInit == 0`.
5. The digit `secondDigit` equals `floor((delta * repunitModTen) / (multiplier - 1))` modulo `10`, where `repunitModTen = (10^diffLen - 1) mod (10 * (multiplier - 1))`.
6. Dividing out `deltaGcd = gcd(delta, multiplier - 1)` and `repunitGcd = gcd(repunitModTen mod reducedDen, reducedDen)` removes all common factors outside `2` and `5`.
7. Because `10^diffLen - 1` is coprime to `10`, canceling factors of `2` and `5` from `numFactor` against `10^secondPos` guarantees a fully reduced fraction.

This table summarizes each term used to validate `delta` and reduce the fraction.

| Term | Meaning |
|---|---|
| `diffLen` | `secondPos - firstPos`, the length of the repunit of nines |
| `multMinusOne` | `multiplier - 1` |
| `tenModulus` | `10 * (multiplier - 1)`, the modulus that preserves the units digit |
| `repunitModTen` | `(10^diffLen - 1) mod tenModulus` |
| `coreDen` | `multMinusOne` after removing `deltaGcd` and `repunitGcd` |
| `commonZeros` | `min(pow2Count, pow5Count)`, trailing zeros appended to `denPrefix` |

Together, these seven terms replace big-integer digit inspection with exact 64-bit math.

For sample `firstPos = 1`, `secondPos = 4`, `multiplier = 13`, we get `diffLen = 3`, `multMinusOne = 12`, `tenModulus = 120`, and `repunitModTen = 39`. Only `delta = 9` satisfies `secondDigit - firstDigit == delta` (`firstDigit = 0`, `secondDigit = 9`). Reducing gives `deltaGcd = 3`, `numFactor = 3`, `coreDen = 4`, and `repunitGcd = 1`, producing `2997 40000` (`0.074925 * 13 = 0.974025`).

## Code

This block computes `powMod` using overflow-safe modular doubling for `tenModulus <= 10^10`.

```nim
proc mulMod(leftVal, rightVal, modulus: int64): int64 =
  var baseVal = leftVal mod modulus
  var factor = rightVal
  var acc = 0'i64
  while factor > 0'i64:
    if (factor and 1'i64) != 0'i64:
      acc = acc + baseVal
      if acc >= modulus:
        acc = acc - modulus
    factor = factor shr 1
    baseVal = baseVal + baseVal
    if baseVal >= modulus:
      baseVal = baseVal - modulus
  result = acc

proc powMod(baseInit: int64, exponentInit: int, modulus: int64): int64 =
  var baseVal = baseInit mod modulus
  var exponent = exponentInit
  var acc = 1'i64 mod modulus
  while exponent > 0:
    if (exponent and 1) != 0:
      acc = mulMod(acc, baseVal, modulus)
    baseVal = mulMod(baseVal, baseVal, modulus)
    exponent = exponent shr 1
  result = acc
```

- Loop bound runs at most `10` squarings for `diffLen <= 999`.
- Modular doubling avoids 64-bit overflow when squaring values near `10^10`.
- Cost is `O(log(diffLen) * log(multiplier))` per query.

This block tests all nine `delta` candidates and verifies the `multiplier * x < 1` bound for `firstPos == 1`.

```nim
  var chosenDelta = 0
  for delta in 1 .. 9:
    let delta64 = int64(delta)
    if firstPos == 1:
      let mult64 = int64(multiplier)
      let overflowTerm = mult64 * delta64 - tenModulus
      if overflowTerm > 0'i64:
        let shiftPow = secondPos - 1
        if shiftPow >= 10:
          continue
        if overflowTerm * pow10Table[shiftPow] >= mult64 * delta64:
          continue
    let quotInit = delta64 div multMinusOne
    let remInit = delta64 mod multMinusOne
    let firstDigit = if remInit > 0'i64: quotInit else: quotInit - 1'i64
    let secondDigit = ((delta64 * repunitModTen) mod tenModulus) div multMinusOne
    if secondDigit - firstDigit == delta64:
      chosenDelta = delta
      break
```

- Checking `shiftPow >= 10` stops `pow10Table` from indexing past `9`.
- Subtracting `1` when `remInit == 0` matches the exact floor of `x * 10^firstPos`.
- Cost is constant time across `9` iterations.

This block divides the base-`10^9` repunit by `repunitGcd` and multiplies by `numFactor`.

```nim
  let fullLimbs = diffLen div 9
  let topDigits = diffLen mod 9
  var limbCount = fullLimbs
  var writeIdx = 0
  var remVal = 0'i64
  if topDigits > 0:
    limbCount = fullLimbs + 1
    let topLimb = pow10Table[topDigits] - 1'i64
    quotLimbs[0] = topLimb div repunitGcd
    remVal = topLimb mod repunitGcd
    writeIdx = 1
  let nineLimb = limbBase - 1'i64
  while writeIdx < limbCount:
    let current = remVal * limbBase + nineLimb
    quotLimbs[writeIdx] = current div repunitGcd
    remVal = current mod repunitGcd
    inc writeIdx

  var carry = 0'i64
  for idx in countdown(limbCount - 1, 0):
    let prod = quotLimbs[idx] * numFactor + carry
    quotLimbs[idx] = prod mod limbBase
    carry = prod div limbBase
```

- Dividing before multiplying keeps every quotient limb below `10^9`.
- `carry` handles the extra leading digit when `numFactor * (10^diffLen - 1)` reaches `1000` digits.
- Cost is `O(diffLen / 9)` per solved query.

This block formats the denominator as one 64-bit prefix followed by `commonZeros` trailing zeros.

```nim
  let commonZeros = if pow2Count < pow5Count: pow2Count else: pow5Count
  let extra2 = pow2Count - commonZeros
  let extra5 = pow5Count - commonZeros
  let denPrefix = coreDen * (1'i64 shl extra2) * pow5Table[extra5]
  outputBuffer.add ' '
  outputBuffer.add $denPrefix
  for zeroIdx in 0 ..< commonZeros:
    outputBuffer.add '0'
  outputBuffer.add '\n'
```

- Since `numFactor <= 9`, `extra2 <= 1` and `extra5 <= 3`, so `denPrefix <= 125 * 10^9`.
- Zero-appending avoids building a second multi-limb integer for the denominator.
- Cost is `O(secondPos)` bytes written to `outputBuffer`.

## Complexity

This table gives the time and space cost for each phase and the full program.

| Phase | Time | Space |
|---|---|---|
| Input scan | `O(inputBytes)` | `O(inputBytes)` |
| Modular power and `delta` scan | `O(testCount * log(secondPos) * log(multiplier))` | `O(1)` |
| Fraction reduction and numerator division | `O(testCount * secondPos / 9)` | `O(secondPos / 9)` |
| Buffered output | `O(outputBytes)` | `O(flushBlockBytes)` |
| Total | `O(testCount * (secondPos + log(secondPos) * log(multiplier)))` | `O(inputBytes + flushBlockBytes)` |

Writing the output dominates total runtime because each fraction holds up to `2011` bytes. A naive big-integer search repeats full GCD and decimal extraction nine times per query.
