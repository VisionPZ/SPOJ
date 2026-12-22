# PROBOR — Probabilistic OR (SPOJ)

<https://www.spoj.com/problems/PROBOR/>

## Problem

Given a drop probability `p` and a list of integers, fold them left to right with a noisy bitwise OR. Each bit pair `(1, 1)` stays `1`, `(0, 0)` stays `0`, and mixed pairs become `0` with probability `p`. Print the expected final value rounded to two decimal places.

The input gives `p` with two decimal digits, then `n`, then `n` non-negative integers `ai`. The output prints one decimal number with two digits after the dot.

The bounds from the statement:

| Item | Bound |
|---|---|
| Probability `p` | `0.00` to `1.00`, two decimal digits |
| List length `n` | `1` to `100` |
| Element value `ai` | `0` to `10^9` (fits in 30 bits) |
| Judge limit | `1000 ms`, `50000 B` source |

The two-digit decimal input lets every probability stay an exact integer fraction over `100^(n-1)`.

The sample case:

```
0.25 4
1 2 3 4
```

```
5.11
```

## Idea

Treat each bit position like an independent coin whose heads chance updates one list item at a time. Multiply each bit's exact rational numerator over a shared power of `100`, then sum weighted bits at the end. Exploring every subset of noisy flips takes `O(2^(30*n))` work, while tracking 30 independent bit probabilities takes only `30` updates per item.

Exact base-`10^9` integers remove floating-point rounding drift at halfway ties.

## Why It Works

Four facts prove the exact bit-by-bit fold.

1. The `#` operator acts on each bit column separately, so bit outcomes never interact.
2. By linearity of expectation, the expected value equals the sum of `2^k * P(bit k = 1)` over bits `0..29`.
3. Writing `p = P / 100` and `q = 1 - p = (100 - P) / 100` gives one shared denominator `100^(n-1)`.
4. At step `t`, bit `1` maps `num_k` to `P * num_k + q * D`, and bit `0` maps it to `q * num_k`.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `dropHundredths` | integer `P = 100 * p`, chance a mixed bit pair becomes `0` |
| `keepHundredths` | integer `Q = 100 - P`, chance a mixed bit pair becomes `1` |
| `denominator` | shared power `D = 100^t` after folding `t + 1` numbers |
| `bitNumerators[k]` | exact numerator of `P(bit k = 1)` over `denominator` |
| `expectedNumerator` | exact sum of `bitNumerators[k] * 2^k` over bits `0..29` |

All numerators share one decimal power denominator, so rounding uses string digits with zero big-integer division.

A script-traced worked example from `gen.py --trace`:

```
bit 0 (weight 1): 1 -> 0.75 -> 0.9375 -> 0.703125  contrib=0.703125
bit 1 (weight 2): 0 -> 0.75 -> 0.9375 -> 0.703125  contrib=1.406250
bit 2 (weight 4): 0 -> 0 -> 0 -> 0.75  contrib=3.000000
sum = 5.109375  rounded = 5.11
```

Adding the three bit contributions gives `5.109375`, which rounds to the sample output `5.11`.

## Code

**Input parsing.** These helpers read `p` as exact hundredths and each integer from the buffered input string.

```nim
proc nextProbabilityHundredths(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '.':
    pos += 1
  var wholePart = 0'i64
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    wholePart = wholePart * 10 + int64(ord(data[pos]) - firstDigitValue)
    pos += 1
  var fracPart = 0'i64
  var fracDigits = 0
  if pos < data.len and data[pos] == '.':
    pos += 1
    while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
      if fracDigits < 2:
        fracPart = fracPart * 10 + int64(ord(data[pos]) - firstDigitValue)
        fracDigits += 1
      pos += 1
  while fracDigits < 2:
    fracPart = fracPart * 10
    fracDigits += 1
  return wholePart * 100 + fracPart
```

The scanner skips blank lines, tabs, and CRLF endings without calling float parsing. It runs in one linear pass over input bytes.

**Big-integer fold.** This loop updates all 30 bit numerators over the shared power of `100`.

```nim
for stepIndex in 1..<itemCount:
  let currentValue = nextInt(inputData, scanPos)
  scaledDenominator = denominator
  scaledDenominator.multiplySmall(keepHundredths)
  for bitIndex in 0..<bitCount:
    let bitValue = (currentValue shr bitIndex) and 1'i64
    if bitValue == 1'i64:
      bitNumerators[bitIndex].multiplyAndAdd(dropHundredths, scaledDenominator)
    else:
      bitNumerators[bitIndex].multiplySmall(keepHundredths)
  denominator.multiplySmall(100'i64)
```

Every `int64` limb holds base `10^9`, so multiplying by `P <= 100` stays far below overflow. At `n = 100`, the denominator is `10^198`, fitting in `23` of the `26` fixed limbs.

**Weighted sum and rounding.** This step adds each bit numerator scaled by `2^k` and rounds exact halfway ties to even.

```nim
var expectedNumerator: BigInt
expectedNumerator.setSmall(0'i64)
for bitIndex in 0..<bitCount:
  expectedNumerator.addShifted(bitNumerators[bitIndex], 1'i64 shl bitIndex)

appendOutput(roundToTwoDecimals(expectedNumerator, itemCount))
outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

Each single-bit shift adds at most `5.4e17` per limb, keeping `int64` arithmetic safe during accumulation. Output writes once through `outputBuffer` with a trailing newline.

## Complexity

Let `n` be the list length, `B = 30` the bit width, and `L = ceil(2*n / 9) <= 23` the limb count.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(input bytes)` | `O(input bytes)` |
| Bit fold | `O(n * B * L)` | `O(B * L)` |
| Weighted sum | `O(B * L)` | `O(L)` |
| Decimal round | `O(L)` | `O(L)` |
| Output | `O(output bytes)` | `O(1)` buffer |

All loops operate on fixed stack arrays with zero heap churn inside the fold.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(n^2 * B)` (worst case ~70,000 limb ops) |
| Space | `O(n * B)` (under 10 KB of limbs) |

A brute-force flip enumeration takes `O(2^(B * n))` time, while exact column tracking finishes in about `1 ms`.
