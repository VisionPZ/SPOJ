# BORING2 — Boring Factorials (Extended) (SPOJ)

<https://www.spoj.com/problems/BORING2/>

## Problem

Compute N! modulo a prime P where N and P can have 100 digits and differ by less than 10^6. Wilson's theorem reduces the factorial to a short tail product and one inverse.

Input starts with T, the number of test cases. Each later line holds two integers N and P, where P is prime. Print N! mod P on one line per case. The answer has at most 100 digits.

| item | bound |
|---|---|
| test cases T | 1 to 999 |
| integer N | 0 < N < 10^100 |
| prime P | 1 < P < 10^100 |
| distance | \|N - P\| < 10^6 |
| judge limit | 15000 ms, 1536 MB |

When N reaches P or exceeds it, the factorial contains P and the answer is zero.

Sample input:

```
3
2 5
5 11
21 71
```

Sample output:

```
2
10
6
```

## Idea

Replace a huge factorial with its missing tail, like balancing a scale by weighing only the few weights that were left off. Wilson's theorem gives (P-1)! ≡ -1 modulo P. The numbers from N+1 to P-1 are the negatives of 1 through d, where d = P-1-N. Their product is (-1)^d × d!, so N! is minus the inverse of that short factorial.

The program stores each big number as an array of 64-bit limbs. It groups the longest run of consecutive tail factors that fits one 64-bit word, then multiplies and reduces the running residue in one division-free 1-word Montgomery step. Initializing the residue to `2^(64 × steps) mod P` cancels every Montgomery factor automatically, so the loop ends with exact `d! mod P`. The group products depend only on the factor values, so one table serves every test, and a binary extended Euclid inverts the residue.

Multiplying from 1 to N needs about 10^100 steps. Multiplying the short tail costs at most 10^6 steps per case, and the shared group table keeps each step near one machine multiply.

## Why It Works

1. Wilson's theorem gives (P-1)! ≡ -1 (mod P) for prime P.
2. When N < P, the identity (P-1)! = N! × (N+1) × … × (P-1) holds.
3. Each missing factor P-j equals -j, for j from 1 to d = P-1-N.
4. The missing product equals (-1)^d × d!, and d < 10^6 because N stays positive.
5. Three consecutive factors fit one 64-bit word, so one Montgomery step clears three factors with no hardware division.
6. Initializing `R = 2^(64 × totalSteps) mod P` cancels the `2^(-64)` factor from each step, leaving exact `d! mod P`.
7. Binary extended Euclid inverts d! with halvings and subtractions, and needs no power of P-2.
8. An odd d keeps the inverse; an even d negates it modulo P.

The main terms and formulas:

| term | meaning |
|---|---|
| `montInv64` | `-P[0]^(-1) mod 2^64` for Montgomery reduction |
| `pow2StepsMod` | computes `2^(64 × totalSteps) mod P` via CIOS Montgomery exponentiation |
| `montRunChunks` | fused 1-word Montgomery multiply-reduce loop over all chunk products |
| `inverseMod` | binary extended Euclid modular inverse |
| `missingCount` | d = P - 1 - N, read from the low limb of the difference |

For N = 5 and P = 11, d = 5. The tail factors read 1, 2, 3, 4, 5, and 120 mod 11 = 10. The inverse of 10 modulo 11 is 10. Since d is odd, the answer stays 10. For N = 2 and P = 5, d = 2 and the inverse of 2 is 3, so the answer is 5 - 3 = 2.

The scale keeps the divisor's top limb high. Without it a quotient estimate can run one limb too large and the correction step repeats.

## Code

**Limbs and 128-bit primitives.** Each big number is a fixed array of 64-bit limbs.

```nim
{.push checks: off.}
{.push stackTrace: off.}
{.push lineTrace: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const maxLimbs = 8
const chunkLimit = 1000000

type
  BigNum = object
    limb: array[0 .. maxLimbs, uint64]
    len: int
```

Nine limbs cover a 100-digit prime, its scaled form, and the product of a residue with one 64-bit word.
The emitted helpers return both halves of a 128-bit product.

```nim
proc mulHigh(leftValue, rightValue: uint64, lowValue: var uint64): uint64 {.inline.} =
  {.emit: """
  unsigned __int128 product = (unsigned __int128)`leftValue` * (unsigned __int128)`rightValue`;
  *`lowValue` = (unsigned long long)product;
  `result` = (unsigned long long)(product >> 64);
  """.}

proc divMod128(highValue, lowValue, divisorValue: uint64, remainderValue: var uint64): uint64 {.inline.} =
  {.emit: """
  unsigned __int128 dividend = ((unsigned __int128)`highValue` << 64) | (unsigned __int128)`lowValue`;
  `result` = (unsigned long long)(dividend / (unsigned __int128)`divisorValue`);
  *`remainderValue` = (unsigned long long)(dividend % (unsigned __int128)`divisorValue`);
  """.}
```

Two machine words give the product, and one instruction pair gives the quotient and remainder.
The compiler emits a single multiply and a single divide for both helpers.

**Parsing and Montgomery helpers.** Decimal text becomes limbs, and `montInv64` computes `-P[0]^(-1) mod 2^64`.

```nim
proc montInv64(p0: uint64): uint64 {.inline.} =
  var x = 1'u64
  for i in 0 .. 5:
    x = x * (2'u64 - p0 * x)
  return 0'u64 - x

proc parseDecimal(text: string): BigNum =
  result.len = 1
  result.limb[0] = 0
  for characterIndex in 0 .. text.len - 1:
    var carry = uint64(int(text[characterIndex]) - 48)
    for limbIndex in 0 .. result.len - 1:
      var lowValue: uint64
      let highValue = mulHigh(result.limb[limbIndex], 10'u64, lowValue)
      let sumValue = lowValue + carry
      result.limb[limbIndex] = sumValue
      carry = highValue + (if sumValue < lowValue: 1'u64 else: 0'u64)
    if carry != 0:
      result.limb[result.len] = carry
      result.len += 1
  trim(result)
```

Parsing multiplies the growing value by ten per digit.
Six Newton steps invert the low limb modulo 2^64.

**Inverse and decimal output.** Halvings and subtractions build the inverse, then base-10^9 groups print it.

```nim
proc inverseMod(value, modulus: BigNum): BigNum =
  let oneValue = makeSmall(1)
  var upper = value
  var lower = modulus
  var upperCoefficient = makeSmall(1)
  var lowerCoefficient = makeSmall(0)
  while compareBig(upper, oneValue) != 0 and compareBig(lower, oneValue) != 0:
    while isEven(upper):
      upper = shiftRightOne(upper)
      if isEven(upperCoefficient):
        upperCoefficient = shiftRightOne(upperCoefficient)
      else:
        upperCoefficient = shiftRightOne(addBig(upperCoefficient, modulus))
    while isEven(lower):
      lower = shiftRightOne(lower)
      if isEven(lowerCoefficient):
        lowerCoefficient = shiftRightOne(lowerCoefficient)
      else:
        lowerCoefficient = shiftRightOne(addBig(lowerCoefficient, modulus))
    if compareBig(upper, lower) >= 0:
      upper = subtractBig(upper, lower)
      upperCoefficient = subtractMod(upperCoefficient, lowerCoefficient, modulus)
    else:
      lower = subtractBig(lower, upper)
      lowerCoefficient = subtractMod(lowerCoefficient, upperCoefficient, modulus)
  var resultValue = upperCoefficient
  if compareBig(upper, oneValue) != 0:
    resultValue = lowerCoefficient
  while compareBig(resultValue, modulus) >= 0:
    resultValue = subtractBig(resultValue, modulus)
  return resultValue
```

An odd limb passes half a base to the limb below it.
Each coefficient stays reduced modulo the prime.
The loop ends when one side reaches one.

**Montgomery chunk loop and driver.** Each case initializes `R = 2^(64 × totalSteps) mod P`, runs all 64-bit chunks in registers, and inverts the final residue.

```nim
  var lo = 0
  var hi = chunkTotal
  while lo < hi:
    let mid = (lo + hi) shr 1
    if int(chunkEnd[mid]) <= missingCount:
      lo = mid + 1
    else:
      hi = mid
  let fullChunks = lo
  let startFactor = if fullChunks > 0: int(chunkEnd[fullChunks - 1]) + 1 else: 1
  var tailProd = 1'u64
  for fv in startFactor .. missingCount:
    tailProd = tailProd * uint64(fv)
  let totalSteps = fullChunks + (if tailProd > 1'u64: 1 else: 0)
  let L = primeModulus.len
  let invP = montInv64(primeModulus.limb[0])
  var residue = pow2StepsMod(totalSteps, primeModulus.limb, L, invP)
  montRunChunks(addr residue[0], unsafeAddr primeModulus.limb[0], L, invP, addr chunkProduct[0], fullChunks, tailProd)
  var tailValue = BigNum()
  tailValue.len = L
  for i in 0 ..< L:
    tailValue.limb[i] = residue[i]
  trim(tailValue)
  if tailValue.len == 1 and tailValue.limb[0] == 0'u64:
    appendOutput("0\n")
    continue
  let inverseValue = inverseMod(tailValue, primeModulus)
  if (missingCount and 1) == 0:
    appendBigDecimal(subtractBig(primeModulus, inverseValue), outputBuffer)
  else:
    appendBigDecimal(inverseValue, outputBuffer)
  outputBuffer.add '\n'
```

Cases with N at least P write zero at once, and `P = 2` is handled before Montgomery reduction.
The table holds each exact group product, and each group costs only multiplications with zero divisions.

## Complexity

Each case multiplies at most 10^6 small factors and inverts one 100-digit residue.

| phase | time | space |
|---|---|---|
| input and parsing | one pass over tokens | one limb array per number |
| triple table | one pass over the largest tail | about 2.6 MB |
| tail product | d steps in 64-bit groups | two limb arrays |
| inversion | about 330 halving rounds | a few limb arrays |
| output | one line per case | block buffer |

| measure | Big O |
|---|---|
| time per case | O(d + L^2) |
| space | O(L + d) |

L is the limb count of P, about 6 for 100 digits.

Multiplying from 1 to N needs about 10^100 steps. Wilson's tail reduces that to at most 10^6 steps, folded into 64-bit groups.
