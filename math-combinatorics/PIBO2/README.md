# PIBO2 — Fibonacci vs Polynomial (HARD) (SPOJ)

<https://www.spoj.com/problems/PIBO2/>

## Problem

A sequence starts at 1, 1 and each later term adds the two previous terms plus a polynomial value at that index. Given the index n and the polynomial coefficients, print the term modulo 1111111111.

Input has one case: a line with n and degree d, then a line with the d+1 coefficients from degree 0 upward. Output one integer.

| item | bound |
|---|---|
| index n | 0 to 1000000000 |
| degree d | 0 to 10000 |
| coefficients | 0 to 1111111110 |
| judge limit | 0.1 s to 10 s, 1536 MB |

The index is far too large for a term-by-term loop. The sample is:

```
10 0
0
```

```
89
```

## Idea

Take differences of the sequence, like peeling one layer off an onion. One difference step keeps the same Fibonacci recurrence and lowers the polynomial degree by one. After d+1 steps the polynomial is gone, so the (d+1)-th difference is a plain Fibonacci-like sequence. Rebuilding the original term from that difference costs one Fibonacci jump and one difference table.

The method is the finite-difference identity `Pib(n) = Δ^(d+1)Pib(n+d+1) - Σ Δ^k P(n+2+k)`. Every table entry is one addition, so the whole run is O(d² + log n). Walking the recurrence term by term would cost O(n d), which is impossible at n = 10^9.

## Why It Works

1. Subtracting consecutive terms turns `Pib(n) = Pib(n-1) + Pib(n-2) + P(n)` into the same recurrence with `ΔPib` and `ΔP`.
2. Repeating that d+1 times removes P, because the (d+1)-th difference of a degree-d polynomial is zero.
3. The remaining sequence `G = Δ^(d+1)Pib` is Fibonacci-like: `G(m) = G(m-1) + G(m-2)`.
4. Two starting values fix it: `G(m) = G(0)·F(m-1) + G(1)·F(m)`, with `F(-1) = 1`.
5. Rearranging the recurrence gives `Pib(n) = ΔPib(n+1) - P(n+2)`, and iterating it d+1 times gives the identity above.
6. The difference table of the first d+3 terms supplies `G(0)` and `G(1)`.

| term | meaning |
|---|---|
| `sequenceValues` | first d+3 terms of the sequence |
| `differenceRow` | its top difference row, holding G(0) and G(1) |
| `homogeneousValue` | G(n+d+1), found by fast doubling |
| `polynomialValues` | P at n+2 through n+2+2d |
| `forcingSum` | the diagonal sum of the P difference table |

A script trace for P(n)=0 and n=10 shows the sequence and its rebuilt value:

```
Pib      1 1 2 3 5 8 13 21 34 55 89
G=ΔPib   0 1 1 2 3 5 8 13 21 34 55 ...
G(11) = G(0)F(10) + G(1)F(11) = 0 + 1*89 = 89
sum of P differences = 0
answer 89 - 0 = 89
```

With P(n)=1 the same steps give G(11)=178 and a forcing sum of 1, so the answer is 177.

## Code

**Input and scanner.** One case is read from the single input buffer.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value
```

The scanner skips the newline and the spaces, so the layout does not matter.

**Polynomial evaluation.** Horner's rule keeps every product inside 64 bits.

```nim
proc evaluatePolynomial(argument: int64): int64 =
  var value: int64 = 0
  var coefficientIndex = coefficients.len - 1
  while coefficientIndex >= 0:
    value = (value * argument + coefficients[coefficientIndex]) mod modulus
    coefficientIndex -= 1
  return value
```

The argument is reduced by the modular multiply, so n up to 10^9 is safe.

**Fast Fibonacci.** Doubling gives F(k) and F(k+1) in log k steps.

```nim
proc fibonacciPair(indexValue: int64): (int64, int64) =
  if indexValue == 0:
    return (0'i64, 1'i64)
  let (earlierValue, laterValue) = fibonacciPair(indexValue shr 1)
  let doubledValue = (earlierValue * ((2 * laterValue - earlierValue + modulus) mod modulus)) mod modulus
  let squaredValue = (earlierValue * earlierValue + laterValue * laterValue) mod modulus
  if (indexValue and 1) == 1:
    return (squaredValue, (doubledValue + squaredValue) mod modulus)
  return (doubledValue, squaredValue)
```

The pair is used twice, once at n+d and once at n+d+1.

**Difference edge.** The first d+3 terms are built, then differenced in place.

```nim
var sequenceValues = newSeq[int64](degreeValue + 3)
sequenceValues[0] = 1
sequenceValues[1] = 1
for stepIndex in 2 .. degreeValue + 2:
  sequenceValues[stepIndex] = (sequenceValues[stepIndex - 1] +
      sequenceValues[stepIndex - 2] + evaluatePolynomial(int64(stepIndex))) mod modulus

var differenceRow = sequenceValues
while differenceRow.len > 2:
  for indexValue in 0 .. differenceRow.len - 2:
    var difference = differenceRow[indexValue + 1] - differenceRow[indexValue]
    if difference < 0:
      difference = difference + modulus
    differenceRow[indexValue] = difference
  differenceRow.setLen(differenceRow.len - 1)
let startDifferenceZero = differenceRow[0]
let startDifferenceOne = differenceRow[1]
```

The row shrinks by one on each pass, and the last row of length two holds G(0) and G(1).

**Jump and rebuild.** The forcing diagonal is subtracted from the Fibonacci jump.

```nim
let shiftedIndex = targetIndex + int64(degreeValue) + 1
let laterFibonacci = fibonacciPair(shiftedIndex)
let earlierFibonacci = fibonacciPair(shiftedIndex - 1)
let homogeneousValue = (startDifferenceZero * earlierFibonacci[0] +
    startDifferenceOne * laterFibonacci[0]) mod modulus

let valueCount = 2 * degreeValue + 1
var polynomialValues = newSeq[int64](valueCount)
for indexValue in 0 .. valueCount - 1:
  polynomialValues[indexValue] = evaluatePolynomial(targetIndex + 2 + int64(indexValue))

var forcingSum: int64 = 0
var activeWidth = valueCount
for orderValue in 0 .. degreeValue:
  forcingSum = forcingSum + polynomialValues[orderValue]
  if forcingSum >= modulus:
    forcingSum = forcingSum - modulus
  for indexValue in 0 .. activeWidth - 2:
    var difference = polynomialValues[indexValue + 1] - polynomialValues[indexValue]
    if difference < 0:
      difference = difference + modulus
    polynomialValues[indexValue] = difference
  activeWidth -= 1
```

The diagonal entries `P(n+2+k)` after k differences are exactly the sum the identity needs.

## Complexity

Setup and rebuild dominate; the Fibonacci jump is tiny.

| phase | time | space |
|---|---|---|
| first terms | O(d²) | O(d) |
| difference edge | O(d²) | O(d) |
| Fibonacci jump | O(log n) | O(1) |
| forcing diagonal | O(d²) | O(d) |

| measure | Big O |
|---|---|
| time | O(d² + log n) |
| space | O(d) |

A term-by-term loop would cost O(n d); the difference identity removes the factor n.
