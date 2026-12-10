# IRECSQRT — Inverse of Recurrence Problem With a Square Root (SPOJ)

<https://www.spoj.com/problems/IRECSQRT/>

## Problem

The statement gives a recurrence in reverse: each term is described through the next one, together with a square root that always removes itself. For each pair of a 64-bit index `n` and a 64-bit modulus `m`, report the term `a_n` modulo `m`.

Input starts with `T`. Each of the next `T` lines holds `n` and `m`, separated by a space. Output has one line per case with `a_n mod m`.

| item | bound |
|---|---|
| cases `T` | 1 to 50000 |
| index `n` | 0 to 2^64 - 1 |
| modulus `m` | 1 to 2^64 - 1 |
| judge limit | 13000 ms, 1536 MB |

The sample below is the statement sample.

```
10
0 10
1 10
2 10
3 10
10 10
100 100
1000 1000
10000 10000
100000 100000
9876543210123456789 1234567890987654321
```

```
1
2
5
5
5
51
251
6251
6251
657422418465782775
```

## Idea

Unfold the inverse recipe like straightening a folded strip: the square root hides a power of two, and the term becomes a product of two powers of two. The closed form is `a_n = (2^n + 1)(2^(n-1) + 1) / 3`.

The program computes the two powers with binary exponentiation modulo a convenient modulus, then divides by three exactly. One division is not modular when the modulus shares a factor of three, so those cases switch to the tripled modulus, or to a three-term linear recurrence when the tripled modulus would overflow 64 bits. Each case costs about `O(log n)` modular products. Walking from `a_0` to `a_n` one step at a time would need up to 2^64 steps, which is impossible.

The takeaway: one closed form plus an exact division handles every 64-bit index.

## Why It Works

1. Put `s = sqrt(1 + 24 a_(n+1))`; the inverse formula gives `16 a_n = (s + 1)(s + 5) / 6`.
2. Solving that relation yields `s = 2 sqrt(1 + 24 a_n) - 3`.
3. With `t = sqrt(1 + 24 a_n)`, the forward step is `a_(n+1) = (t - 1)(t - 2) / 6`.
4. Induction from `a_0 = 1` gives `t = 3 + 2^(n+1)`.
5. Hence `a_n = (2^n + 1)(2^(n-1) + 1) / 3`.
6. Powers `4`, `2`, and `1` obey `x^3 - 7x^2 + 14x - 8 = 0`, so `a_n = 7a_(n-1) - 14a_(n-2) + 8a_(n-3)`.
7. For a modulus coprime to three, the inverse of three exists; otherwise compute modulo `3m` and divide the residue by three exactly.

| term | meaning |
|---|---|
| `a_n` | `(2^n + 1)(2^(n-1) + 1) / 3` |
| `tripledModulus` | `3 * m`, used when three divides `m` |
| `inverseThree` | the number that multiplies to one modulo `m` |
| `kitamasaTerm` | polynomial exponentiation for the three-term recurrence |

A script over small indices gives the table below.

| n | 2^n | closed form | value mod 100 |
|---|---|---|---|
| 0 | 1 | 1 | 1 |
| 1 | 2 | 2 | 2 |
| 2 | 4 | 5 | 5 |
| 3 | 8 | 15 | 15 |
| 4 | 16 | 51 | 51 |

For `n = 4` and `m = 100`, the closed form is 51, which matches the table.

## Code

**Fast 128-bit product.** One imported C helper multiplies two 64-bit values and reduces the 128-bit product exactly.

```nim
{.emit: """
static unsigned long long irecsqrt_mul_mod(unsigned long long a, unsigned long long b, unsigned long long m) {
  return (unsigned long long)(((unsigned __int128)a * b) % m);
}
""".}

const flushBlockBytes = 1 shl 17
const unsignedMaximum = 18446744073709551615'u64
const modulusThirdLimit = unsignedMaximum div 3
```

The helper removes the need for a hand-written limb reduction.

`modulusThirdLimit` marks the largest modulus whose triple still fits in 64 bits.

**Input and powers.** The scanner reads unsigned 64-bit values; `powMod` squares one factor per bit.

```nim
proc mulMod(leftValue, rightValue, modulus: uint64): uint64 {.
    importc: "irecsqrt_mul_mod", nodecl.}

proc addMod(leftValue, rightValue, modulus: uint64): uint64 =
  if leftValue >= modulus - rightValue:
    return leftValue - (modulus - rightValue)
  return leftValue + rightValue

proc subMod(leftValue, rightValue, modulus: uint64): uint64 =
  if leftValue >= rightValue:
    return leftValue - rightValue
  return modulus - (rightValue - leftValue)

proc powMod(baseValue, exponentValue, modulus: uint64): uint64 =
  var resultValue = 1'u64 mod modulus
  var factor = baseValue mod modulus
  var exponentLeft = exponentValue
  while exponentLeft > 0'u64:
    if (exponentLeft and 1'u64) == 1'u64:
      resultValue = mulMod(resultValue, factor, modulus)
    factor = mulMod(factor, factor, modulus)
    exponentLeft = exponentLeft shr 1
  return resultValue

proc inverseThree(modulus: uint64): uint64 =
  let quotient = modulus div 3
  if modulus mod 3 == 1'u64:
    return 2'u64 * quotient + 1'u64
  return quotient + 1'u64
```

`addMod` and `subMod` keep every intermediate residue in range.

`powMod` uses one multiplication per exponent bit, so a 64-bit index costs 64 steps.

**Term selection.** The first branch uses the inverse of three; the second uses the tripled modulus; the last uses the linear recurrence.

```nim
proc sequenceTerm(exponentValue, modulus: uint64): uint64 =
  if modulus <= 1'u64:
    return 0'u64
  if exponentValue == 0'u64:
    return 1'u64 mod modulus
  if modulus mod 3'u64 != 0'u64:
    let currentPower = powMod(2'u64, exponentValue, modulus)
    let previousPower = powMod(2'u64, exponentValue - 1'u64, modulus)
    let productValue = mulMod((currentPower + 1'u64) mod modulus,
                              (previousPower + 1'u64) mod modulus, modulus)
    return mulMod(productValue, inverseThree(modulus), modulus)
  if modulus <= modulusThirdLimit:
    let tripledModulus = modulus * 3'u64
    let currentPower = powMod(2'u64, exponentValue, tripledModulus)
    let previousPower = powMod(2'u64, exponentValue - 1'u64, tripledModulus)
    let productValue = mulMod((currentPower + 1'u64) mod tripledModulus,
                              (previousPower + 1'u64) mod tripledModulus,
                              tripledModulus)
    return productValue div 3'u64
  return kitamasaTerm(exponentValue, modulus)
```

The triple branch keeps the residue divisible by three before the exact division.

The recurrence branch is used only when `3 * m` exceeds 64 bits.

**Case loop.** Each answer is appended to one buffer and flushed at the end.

```nim
let caseCount = nextUInt(inputData, scanPos)
for caseIndex in 0 .. int(caseCount) - 1:
  let exponentValue = nextUInt(inputData, scanPos)
  let modulus = nextUInt(inputData, scanPos)
  appendOutput($sequenceTerm(exponentValue, modulus))
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

The loop reads every case after the count.

The final write sends one buffered block.

## Complexity

Exponentiation dominates each case.

| phase | time | space |
|---|---|---|
| input | one pass over `2T` integers | one input string |
| powering | two 64-bit exponentiations | a few integers |
| fallback | 64 polynomial products | three coefficients |
| output | one line per case | one block buffer |

| measure | Big O |
|---|---|
| time | `O(T log n)` |
| space | `O(1)` besides input and output |

Iterating the recurrence to index `n` would cost `O(n)` steps, which is hopeless at 2^64.
