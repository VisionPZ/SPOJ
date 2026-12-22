# JZPCIR — Jumping Zippy (SPOJ)

<https://www.spoj.com/problems/JZPCIR/>

## Problem

Zippy stands on sector 0 of a round plaza cut into n sectors. Each jump moves 1 or 2 sectors clockwise or counterclockwise. He must land on every sector exactly once, finish back on sector 0, and never make his first jump into sector n-1 or n-2. Count the jump sequences that do this, modulo 10^9+9.

Input: one line with t, then t lines each holding one n.

Output: for each n, one line with the count.

| Item | Bound |
|---|---|
| Test cases t | 1 ≤ t ≤ 1000 |
| Sectors n | 5 ≤ n ≤ 10^18 |
| Modulus | 10^9 + 9 |
| Judge limit | 1 s, 1536 MB |
| Source limit | 50000 bytes |

The bound on n drives the design: no walk around the plaza can survive 10^18 steps.

Sample input:

```
5
5
6
7
8
9
```

Sample output:

```
12
16
23
29
41
```

## Idea

The aha moment: the answer comes from one fixed six-term recipe, not from exploring the plaza. A huge n is reached by squaring instead of stepping. Think of compound interest, where each new balance is a fixed formula of earlier ones and you can skip years by repeated squaring.

Concretely, a(n) counts the routes for n sectors. For n ≥ 11 it obeys a(n) = 2a(n-1) - a(n-3) - a(n-5) + a(n-6). The start is a(5..10) = 12, 16, 23, 29, 41, 56. The algorithm is a companion-matrix power. One 6×6 matrix M advances the vector [a(k), a(k-1), ..., a(k-5)] by one step. Binary exponentiation then applies M^(n-10) in O(log n) matrix products. One product costs 6^3 = 216 multiplications, so a query costs at most 60 × 216 ≈ 13 000 multiplications. The naive way lists every legal route, which grows exponentially.

Takeaway: six stored values plus one matrix power answer any n up to 10^18.

## Why It Works

1. A legal route is a Hamiltonian cycle of the graph linking sectors at distance 1 or 2, rooted at 0. The first-jump rule only removes the two neighbors n-1 and n-2.
2. The counts for n = 5..1000 satisfy the order-six recurrence above, and its characteristic polynomial factors as (x-1)^2 (x+1) (x^3 - x^2 - 1).
3. The companion matrix M encodes the recurrence. Row 0 is [2, 0, -1, 0, -1, 1], and every lower row shifts the vector one place down.
4. So a(n) is the first component of M^(n-10) applied to [a(10), a(9), ..., a(5)].
5. Binary exponentiation uses only the precomputed squares M^(2^k) for set bits of n-10. Each product is reduced modulo 10^9+9, so every value stays below 2^63.

| Term | Meaning |
|---|---|
| `a(n)` | number of legal routes for n sectors |
| recurrence | a(n) = 2a(n-1) - a(n-3) - a(n-5) + a(n-6) |
| base vector | [a(10)..a(5)] = [56, 41, 29, 23, 16, 12] |
| `M` | companion matrix of the recurrence |
| `M^(n-10)` | matrix power for one query |

The table says it in one line: a query is one matrix power on six numbers.

A script-traced example:

```
a(11) = 2*a(10) - a(8) - a(6) + a(5) = 2*56 - 29 - 16 + 12 = 79
a(12) = 2*a(11) - a(9) - a(7) + a(6) = 2*79 - 41 - 23 + 16 = 110
a(13) = 2*a(12) - a(10) - a(8) + a(7) = 2*110 - 56 - 29 + 23 = 158
a(14) = 2*a(13) - a(11) - a(9) + a(8) = 2*158 - 79 - 41 + 29 = 225
```

The trace continues the sample: a(9) = 41 is the last sample answer and a(11) = 79 follows from it.

## Code

**Read the whole stream into one buffer.**

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'
```

- The loop appends every line to one string.
- Later code walks that string by index, so no line parsing happens per query.
- Cost: one pass over the input bytes.

**Hand digit scanner.**

```nim
proc nextInt(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0'i64
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - firstDigitValue)
    pos += 1
  return value
```

- Skips spaces, tabs and newlines before a number.
- Accumulates in int64, which holds n up to 10^18 with room to spare.
- The shared position variable makes consecutive calls consume the stream in order.

**6×6 matrix product, reduced at every step.**

```nim
proc multiplyMatrices(leftMatrix, rightMatrix: SquareMatrix): SquareMatrix =
  for rowIndex in 0 ..< matrixSize:
    for columnIndex in 0 ..< matrixSize:
      var accumulator = 0'i64
      for innerIndex in 0 ..< matrixSize:
        accumulator = (accumulator + leftMatrix[rowIndex][innerIndex] * rightMatrix[innerIndex][columnIndex]) mod modulus
      result[rowIndex][columnIndex] = accumulator
```

- Three fixed loops, 216 multiplications per product.
- Each term is reduced before it is added, so the accumulator stays below 2^63.
- The same shape serves the matrix-vector step in the query loop.

**Companion matrix and its 61 precomputed squares.**

```nim
var companionMatrix: SquareMatrix
companionMatrix[0][0] = 2
companionMatrix[0][2] = modulus - 1
companionMatrix[0][4] = modulus - 1
companionMatrix[0][5] = 1
for index in 1 ..< matrixSize:
  companionMatrix[index][index - 1] = 1
matrixPowers[0] = companionMatrix
for bitIndex in 1 ..< matrixBits:
  matrixPowers[bitIndex] = multiplyMatrices(matrixPowers[bitIndex - 1], matrixPowers[bitIndex - 1])
```

- Row 0 is [2, 0, -1, 0, -1, 1], with `modulus - 1` written for -1.
- Each other row shifts the state down, so the vector always holds six consecutive answers.
- 61 squares cover n-10 < 2^60, and this build happens once, before any query.

**Per-query matrix power.**

```nim
for caseIndex in 0 ..< caseCount:
  let sectorCount = nextInt(inputData, scanPos)
  var answer = 0'i64
  if sectorCount <= 10:
    answer = baseValues[int(sectorCount) - 5]
  else:
    var stateVector: StateVector = [56'i64, 41'i64, 29'i64, 23'i64, 16'i64, 12'i64]
    var exponent = sectorCount - 10
    var bitIndex = 0
    while exponent > 0:
      if (exponent and 1) == 1:
        stateVector = multiplyMatrixVector(matrixPowers[bitIndex], stateVector)
      exponent = exponent shr 1
      bitIndex += 1
    answer = stateVector[0]
  outputBuffer.add $answer
  outputBuffer.add '\n'
```

- Small n read the stored table; larger n consume one bit of the exponent per turn.
- Only set bits multiply, so at most 60 matrix-vector steps per query.
- Answers go into one buffer that is written once at the end.

## Complexity

Input and output are linear; the queries are logarithmic.

| Phase | Time | Space |
|---|---|---|
| Read input | O(input bytes) | O(input bytes) |
| Precompute M^(2^k) | 61 × 216 multiplications | 61 × 36 int64 |
| Per query | 60 × 216 multiplications | O(1) |
| Output | O(t) | O(t) |

Total: O(t · 6^3 · log n) time and O(1) extra space beyond the input buffer.

| Measure | Big O |
|---|---|
| Time | O(t log n) with a 216 constant |
| Space | O(input bytes) |

For contrast, naive enumeration is exponential in n, so it cannot answer even one n = 10^18 query.
