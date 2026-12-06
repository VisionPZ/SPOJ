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

The program stores each big number as an array of 64-bit limbs. It groups the longest run of consecutive tail factors that fits one 64-bit word, then reduces the running residue once with a single long-division step. The group products depend only on the factor values, so one table serves every test. A binary extended Euclid inverts the residue.

Multiplying from 1 to N needs about 10^100 steps. Multiplying the short tail costs at most 10^6 steps per case, and the shared group table keeps each step near one machine multiply.

## Why It Works

1. Wilson's theorem gives (P-1)! ≡ -1 (mod P) for prime P.
2. When N < P, the identity (P-1)! = N! × (N+1) × … × (P-1) holds.
3. Each missing factor P-j equals -j, for j from 1 to d = P-1-N.
4. The missing product equals (-1)^d × d!, and d < 10^6 because N stays positive.
5. Three consecutive factors fit one 64-bit word, so one long division clears three factors.
6. The scaled modulus P × k keeps the top limb at or above 2^63, which bounds the quotient estimate.
7. Binary extended Euclid inverts d! with halvings and subtractions, and needs no power of P-2.
8. An odd d keeps the inverse; an even d negates it modulo P.

The main terms and formulas:

| term | meaning |
|---|---|
| `mulHigh` | high half of a 64-bit by 64-bit product |
| `divMod128` | quotient and remainder of a 128-bit value by a 64-bit value |
| `scaleSmall` | multiplies a limb array by one small factor |
| `reduceHot` | one long-division step by the scaled prime |
| `normalizer` | scale factor that lifts the top limb of P to at least 2^63 |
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
const maxLimbs = 9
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

**Parsing and small scaling.** Decimal text becomes limbs, and a small factor scales the modulus.

```nim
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

proc scaleSmall(value: BigNum, factor: uint64): BigNum =
  var carry = 0'u64
  for limbIndex in 0 .. value.len - 1:
    var lowValue: uint64
    let highValue = mulHigh(value.limb[limbIndex], factor, lowValue)
    let sumValue = lowValue + carry
    result.limb[limbIndex] = sumValue
    carry = highValue + (if sumValue < lowValue: 1'u64 else: 0'u64)
  result.len = value.len
  if carry != 0:
    result.limb[result.len] = carry
    result.len += 1

proc divideSmall(value: BigNum, divisor: uint64): BigNum =
  result.len = value.len
  var carry = 0'u64
  for limbIndex in countdown(value.len - 1, 0):
    var remainderValue: uint64
    result.limb[limbIndex] = divMod128(carry, value.limb[limbIndex], divisor, remainderValue)
    carry = remainderValue
  trim(result)
```

Parsing multiplies the growing value by ten per digit.
Scaling multiplies by the normalizer, one 64-bit word.
Dividing by the normalizer recovers the plain residue.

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

**Hot reduction.** One long-division step clears the scaled residue after one group product.

```nim
proc reduceHot(value: var array[0 .. maxLimbs, uint64], valueLength: var int) {.inline.} =
  if valueLength < modulusLength:
    return
  let topDivisor = modulusLimbs[modulusLength - 1]
  var highValue = 0'u64
  if valueLength > modulusLength:
    highValue = value[modulusLength]
  var remainderEstimate: uint64
  var quotientEstimate = divMod128(highValue, value[modulusLength - 1], topDivisor, remainderEstimate)
  if modulusLength >= 2:
    let secondDivisor = modulusLimbs[modulusLength - 2]
    let thirdValue = value[modulusLength - 2]
    while true:
      var lowProduct: uint64
      let highProduct = mulHigh(quotientEstimate, secondDivisor, lowProduct)
      if highProduct < remainderEstimate or (highProduct == remainderEstimate and lowProduct <= thirdValue):
        break
      quotientEstimate -= 1
      let previous = remainderEstimate
      remainderEstimate = remainderEstimate + topDivisor
      if remainderEstimate < previous:
        break
```

The quotient estimate comes from the top two limbs.
The correction step removes at most one unit of slack.
A negative result adds the modulus back once.

**Tail product and report.** One table of triple products serves every case.

```nim
  for chunkIndex in 0 ..< chunkTotal:
    if int(chunkEnd[chunkIndex]) > missingCount:
      break
    let factor = chunkProduct[chunkIndex]
    var carry = 0'u64
    for limbIndex in 0 ..< residueLength:
      var lowValue: uint64
      let highValue = mulHigh(residue[limbIndex], factor, lowValue)
      let sumValue = lowValue + carry
      product[limbIndex] = sumValue
      carry = highValue + (if sumValue < lowValue: 1'u64 else: 0'u64)
    product[residueLength] = carry
    var productLength = residueLength + 1
    reduceHot(product, productLength)
    for limbIndex in 0 ..< productLength:
      residue[limbIndex] = product[limbIndex]
    residueLength = productLength
    factorValue = int(chunkEnd[chunkIndex]) + 1
```

Cases with N at least P write zero at once.
The table holds each exact group product.
Each group costs one residue multiply and one long division.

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
