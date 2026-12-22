# BTCODE_E — Recover Polynomials (SPOJ)

<https://www.spoj.com/problems/BTCODE_E/>

## Problem

Each test case gives values of a degree-`n` polynomial at `n + 1` equally spaced points modulo `1000000007`. The program recovers the unique coefficients `a0` through `an` in `[0, 1000000006]`.

Input starts with `t`, the number of test cases. Each case gives `n`, `x0`, and `d` on one line, then `g0` through `gn` on the next line. Output prints `a0` through `an` on one line per case, separated by single spaces.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases `t` | `1 <= t <= 25` |
| Degree `n` | `1 <= n <= 1000` |
| Start point `x0` | `0 <= x0 <= 100000` |
| Step size `d` | `0 < d <= 10000` |
| Values `gi` | `0 <= gi <= 10^9` |
| Modulus | `1000000007` (prime) |
| Time limit | `2.090 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Because `n <= 1000` and `t <= 25`, a quadratic algorithm per case fits comfortably inside the limit.

The sample input from the statement:

```
1
3 1 1
10 26 58 112
```

The matching sample output:

```
4 3 2 1
```

## Idea

Recovering a polynomial from equally spaced samples resembles reading acceleration by subtracting consecutive speeds. Forward differences (repeated neighbor subtractions) turn the samples into Newton coefficients in `O(n^2)` time. Nested multiplication (Horner's method) expands that Newton form back into standard coefficients in another `O(n^2)` pass. Direct Gaussian elimination takes `O(n^3)` time, which performs roughly a thousand times more work at `n = 1000`.

Equal spacing turns an `O(n^3)` linear system into two tight `O(n^2)` loops.

## Why It Works

1. Equal spacing keeps all sample points distinct modulo `1000000007` because `n * d <= 10^7` stays below the prime.
2. Each forward-difference pass lowers the polynomial degree by one and isolates the next Newton term at `x0`.
3. Dividing the `order`-th leading difference by `order! * d^order` cancels the factorial and step scaling at once.
4. Working from high degree down to zero multiplies the polynomial by `x - rootValue` and adds the next Newton term.
5. Every product and sum stays at most `1000000006^2 + 1000000006`, which fits inside a signed 64-bit integer.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `moduloValue` | Prime modulus `1000000007` |
| `differences[index]` | Running forward difference table for the current case |
| `inverseFactorial[order]` | Modular inverse of `order!`, precomputed once up to `1000` |
| `inverseStepPower` | Modular inverse of `d^order`, updated by one multiply per order |
| `newtonCoefficients[order]` | Scaled term `differences[0] * inverseFactorial[order] * inverseStepPower` |
| `rootValue` | Sample point `(startMod + order * stepMod) mod moduloValue` |
| `negRoot` | Additive inverse of `rootValue` modulo `moduloValue` |
| `coefficients[index]` | Coefficient of `x^index` during and after Horner expansion |

All working arrays stay preallocated once outside the test-case loop.

A script trace of the sample `n = 3, x0 = 1, d = 1, g = [10, 26, 58, 112]`:

```
Forward differences and Newton coefficients:
k=0: diff=[10, 26, 58, 112] -> delta0=10 -> e[0]=10
k=1: diff=[16, 32, 54] -> delta0=16 -> e[1]=16
k=2: diff=[16, 22] -> delta0=16 -> e[2]=8
k=3: diff=[6] -> delta0=6 -> e[3]=1

Horner expansion:
start: a=[1]
k=2, root=3: a=[5, 1]
k=1, root=2: a=[6, 3, 1]
k=0, root=1: a=[4, 3, 2, 1]
```

The final array `[4, 3, 2, 1]` represents `x^3 + 2x^2 + 3x + 4`, matching the sample output.

## Code

**Precompute inverse factorials.** This block builds factorials up to `maxDegree` and derives their modular inverses once.

```nim
var factorial: array[maxDegree + 1, int64]
var inverseFactorial: array[maxDegree + 1, int64]
factorial[0] = 1'i64
for index in 1..maxDegree:
  factorial[index] = (factorial[index - 1] * int64(index)) mod moduloValue
inverseFactorial[maxDegree] = powerModulo(factorial[maxDegree], moduloValue - 2)
for index in countdown(maxDegree - 1, 0):
  inverseFactorial[index] = (inverseFactorial[index + 1] * int64(index + 1)) mod moduloValue
```

The loop runs `maxDegree` steps once for the entire run. Computing one inverse via Fermat's theorem avoids `1000` separate exponentiations. This phase costs `O(maxDegree + log moduloValue)` time.

**Compute Newton coefficients.** This block extracts forward differences in place and scales each leading term.

```nim
  let inverseStep = powerModulo(stepMod, moduloValue - 2)
  var inverseStepPower = 1'i64
  for order in 0..degree:
    let scaled = (differences[0] * inverseFactorial[order]) mod moduloValue
    newtonCoefficients[order] = (scaled * inverseStepPower) mod moduloValue
    inverseStepPower = (inverseStepPower * inverseStep) mod moduloValue
    let limit = degree - order
    for index in 0..<limit:
      var delta = differences[index + 1] - differences[index]
      if delta < 0:
        delta += moduloValue
      differences[index] = delta
```

The inner loop runs `degree * (degree + 1) / 2` times per case. Adding `moduloValue` when `delta < 0` replaces a slow division inside the inner loop. Because `differences` stays in `[0, moduloValue - 1]`, each subtraction avoids negative remainders.

**Expand with Horner's method.** This block converts the Newton form into standard monomial coefficients.

```nim
  coefficients[0] = newtonCoefficients[degree]
  var currentDegree = 0
  for order in countdown(degree - 1, 0):
    let rootValue = (startMod + int64(order) * stepMod) mod moduloValue
    let negRoot = if rootValue == 0: 0'i64 else: moduloValue - rootValue
    coefficients[currentDegree + 1] = coefficients[currentDegree]
    for index in countdown(currentDegree, 1):
      coefficients[index] = (coefficients[index - 1] + negRoot * coefficients[index]) mod moduloValue
    coefficients[0] = (newtonCoefficients[order] + negRoot * coefficients[0]) mod moduloValue
    currentDegree += 1
```

The inner loop runs `degree * (degree + 1) / 2` times per case. Using `negRoot` keeps every product non-negative and avoids signed modulo pitfalls. Updating `coefficients` downward prevents overwriting `coefficients[index - 1]` before reading it.

**Read and flush in blocks.** This scanner parses signed integers from one input buffer and flushes output in `256 KiB` chunks.

```nim
proc nextInt(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    pos += 1
  var negative = false
  if pos < data.len and data[pos] == '-':
    negative = true
    pos += 1
  var value = 0'i64
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10'i64 + int64(int(data[pos]) - firstDigitValue)
    pos += 1
  if negative:
    return -value
  return value
```

The scanner skips blank lines, tabs, extra spaces, and carriage returns without allocating tokens. It checks `'-'` explicitly so negative values do not lose their sign. Total scanning cost is linear in the input byte count.

## Complexity

Cost breakdown across each phase of the program:

| Phase | Time | Space |
|---|---|---|
| Input read | `O(input bytes)` | `O(input bytes)` |
| Inverse factorial setup | `O(maxDegree + log moduloValue)` | `O(maxDegree)` |
| Forward differences | `O(t * n^2)` | `O(maxDegree)` |
| Horner expansion | `O(t * n^2)` | `O(maxDegree)` |
| Output buffering | `O(output bytes)` | `O(flushBlockBytes)` |

Working memory stays fixed at a few small arrays plus the I/O buffers.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(t * n^2 + maxDegree + input bytes + output bytes)` |
| Space | `O(maxDegree + input bytes + flushBlockBytes)` |

Naive Gaussian elimination costs `O(t * n^3)` time, while this method cuts a full factor of `n`.
