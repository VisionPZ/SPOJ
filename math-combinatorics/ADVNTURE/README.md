# ADVNTURE — Adventure (SPOJ)

<https://www.spoj.com/problems/ADVNTURE/>

## Problem

Given integers $A$, $B$, $C$, and $K$, sum $K^{\gcd(x,y,z)}$ over every integer point $(x, y, z) \neq (0, 0, 0)$ in $[0, A] \times [0, B] \times [0, C]$ modulo $10^9 + 7$. The greatest common divisor $\gcd(x, y, z)$ counts the straight-line steps between consecutive lattice points from the origin to $(x, y, z)$.

The first line holds $T$, the number of test cases. Each of the next $T$ lines holds four integers $A$, $B$, $C$, and $K$. Print one integer per line for each test case.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases $T$ | $1 \le T \le 1000$ |
| Coordinate limits $A, B, C$ | $0 \le A, B, C \le 50000$ |
| Activity choices $K$ | $1 \le K \le 10$ |
| Judge limit | $3134$ ms, $1536$ MB |

The $50000^3$ box size rules out checking points one by one.

The sample input and output:

```
3
0 0 5 2
0 2 2 5
4 4 4 9
```

```
62
100
53388
```

## Idea

Group points by common divisor instead of visiting every point. Think of sorting beads into numbered jars where each jar shares a common step size.

Instead of summing over every lattice point, Möbius inversion rewrites the answer as a sum over step sizes $d$. A small precomputed table stores cumulative weights $P_K[d]$ for each used value of $K \in \{2, \dots, 10\}$. Each query then jumps across ranges of $d$ that share the same floor quotients $(\lfloor A/d \rfloor, \lfloor B/d \rfloor, \lfloor C/d \rfloor)$.

Checking every point takes $O(ABC)$ per query, which is far too slow for $50000^3$. Jumping by divisor blocks cuts each query to $O(\sqrt{\max(A,B,C)})$ steps.

## Why It Works

Four facts prove the formula holds for all non-negative coordinates.

1. Every nonzero point $(x, y, z)$ has a positive divisor $g = \gcd(x, y, z) \le M = \max(A, B, C)$, even when one or two coordinates are zero.
2. For any $d \ge 1$, the count of nonzero points divisible by $d$ is $F(d) = (\lfloor A/d \rfloor + 1)(\lfloor B/d \rfloor + 1)(\lfloor C/d \rfloor + 1) - 1$.
3. By Möbius inversion, the weight $h_K(d) = \sum_{g \mid d} K^g \mu(d/g)$ satisfies $\sum_{d=1}^{M} F(d) h_K(d) = \sum_{(x,y,z)\neq 0} K^{\gcd(x,y,z)}$.
4. When $K = 1$, $h_1(1) = 1$ and $h_1(d) = 0$ for $d > 1$, so the answer reduces directly to $F(1) \bmod (10^9 + 7)$.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `modValue` | Prime modulus $10^9 + 7$ |
| `mobius[d]` | Möbius value $\mu(d) \in \{-1, 0, 1\}$ |
| `convolution[d]` | Weight $h_K(d) = \sum_{g \mid d} K^g \mu(d/g)$ |
| `prefixRows[K][d]` | Prefix sum $\sum_{i=1}^{d} h_K(i) \bmod (10^9 + 7)$ |
| `tripleCount` | Nonzero lattice points divisible by every $d$ in `[leftPos, rightPos]` |

Each range `[leftPos, rightPos]` shares one `tripleCount` and reads one range sum from `prefixRows`.

A traced example for the third sample case $A = 4, B = 4, C = 4, K = 9$:

```
d | (qa, qb, qc) | F(d) | h_K(d) | F(d) * h_K(d)
1 | (4, 4, 4) | 124 | 9 | 1116
2 | (2, 2, 2) | 26 | 72 | 1872
3 | (1, 1, 1) | 7 | 720 | 5040
4 | (1, 1, 1) | 7 | 6480 | 45360
total = 53388
```

Notice $d = 3$ and $d = 4$ share quotient tuple $(1, 1, 1)$ and $F(d) = 7$, matching the block sum $7 \times (720 + 6480) = 50400$.

The total $1116 + 1872 + 50400 = 53388$ matches the sample output.

## Code

**Fast buffered I/O.** Reads all input once into `inputData`, scans integers by index, and flushes output in 256 KiB chunks.

```nim
const modValue = 1000000007'i64
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const maxActivityCount = 10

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
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Skipping non-digits handles blank lines, tabs, and trailing spaces. It works safely because all inputs are non-negative integers. The buffer flushes at `262144` bytes and again at program exit.

**Linear Möbius sieve.** Computes $\mu(d)$ up to `maxCoord` in one linear pass over integers.

```nim
  var mobius = newSeq[int8](maxCoord + 1)
  var isComposite = newSeq[bool](maxCoord + 1)
  var primes = newSeq[int]()
  mobius[1] = 1
  for candidate in 2..maxCoord:
    if not isComposite[candidate]:
      primes.add candidate
      mobius[candidate] = -1
    for prime in primes:
      let multiple = candidate * prime
      if multiple > maxCoord:
        break
      isComposite[multiple] = true
      if candidate mod prime == 0:
        mobius[multiple] = 0
        break
      mobius[multiple] = -mobius[candidate]
```

Each composite number is marked once by its smallest prime factor. Stopping when `candidate mod prime == 0` assigns zero to numbers with squared prime factors. Total work is $O(M)$ where $M = \max(A, B, C)$.

**Dirichlet convolution prefix table.** Builds `prefixRows[activity]` only for values of $K \in \{2, \dots, 10\}$ that appear in the input.

```nim
  var powers = newSeq[int64](maxCoord + 1)
  var convolution = newSeq[int64](maxCoord + 1)
  for activity in 2..maxActivityCount:
    if not usedActivity[activity]:
      continue
    powers[0] = 1
    let base = int64(activity)
    for exponent in 1..maxCoord:
      powers[exponent] = (powers[exponent - 1] * base) mod modValue
    for idx in 1..maxCoord:
      convolution[idx] = 0
    for divisor in 1..maxCoord:
      let muSign = mobius[divisor]
      if muSign == 0:
        continue
      var quotient = 1
      var multiple = divisor
      if muSign > 0:
        while multiple <= maxCoord:
          convolution[multiple] += powers[quotient]
          quotient += 1
          multiple += divisor
      else:
        while multiple <= maxCoord:
          convolution[multiple] -= powers[quotient]
          quotient += 1
          multiple += divisor
    prefixRows[activity] = newSeq[int32](maxCoord + 1)
    var running = 0'i64
    for idx in 1..maxCoord:
      var term = convolution[idx] mod modValue
      if term < 0:
        term += modValue
      running += term
      if running >= modValue:
        running -= modValue
      prefixRows[activity][idx] = int32(running)
```

Skipping `muSign == 0` avoids zero updates. Keeping `convolution` as `int64` prevents overflow while adding and subtracting signed terms before normalizing modulo `modValue`. Storing prefix sums as `int32` keeps all ten rows within about 2 MB.

**Divisor-block query loop.** Answers each test case by grouping indices `leftPos..rightPos` with identical quotients `(quotA, quotB, quotC)`.

```nim
    if activity == 1:
      answer = (int64(limitA + 1) * int64(limitB + 1) * int64(limitC + 1) - 1'i64) mod modValue
    else:
      var leftPos = 1
      while leftPos <= maxSide:
        let quotA = limitA div leftPos
        let quotB = limitB div leftPos
        let quotC = limitC div leftPos
        var rightPos = maxSide
        if quotA > 0:
          let nextA = limitA div quotA
          if nextA < rightPos:
            rightPos = nextA
        if quotB > 0:
          let nextB = limitB div quotB
          if nextB < rightPos:
            rightPos = nextB
        if quotC > 0:
          let nextC = limitC div quotC
          if nextC < rightPos:
            rightPos = nextC
        var blockSum = int64(prefixRows[activity][rightPos]) - int64(prefixRows[activity][leftPos - 1])
        if blockSum < 0:
          blockSum += modValue
        let tripleCount = (int64(quotA + 1) * int64(quotB + 1) * int64(quotC + 1) - 1'i64) mod modValue
        answer = (answer + tripleCount * blockSum) mod modValue
        leftPos = rightPos + 1
```

Checking `quotA > 0` prevents division by zero when an axis has reached zero. With `limitA, limitB, limitC <= 50000`, the product `(quotA + 1)(quotB + 1)(quotC + 1)` never exceeds $1.26 \times 10^{14}$, fitting comfortably in `int64`. Each iteration advances `leftPos` to `rightPos + 1` in $O(\sqrt{M})$ total iterations.

## Complexity

Let $M = \max(A, B, C)$ across all queries and $K_{\max} = 10$.

| Phase | Time | Space |
|---|---|---|
| Input read and scan | $O(\text{input bytes})$ | $O(\text{input bytes} + T)$ |
| Möbius sieve | $O(M)$ | $O(M)$ |
| Convolution prefix table | $O(K_{\max} M \log M)$ | $O(K_{\max} M)$ |
| Queries | $O(T \sqrt{M})$ | $O(1)$ |
| Output buffer | $O(T)$ | $O(1)$ |

Table precomputation is shared across all queries, and `prefixRows` stays compact in memory.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | $O(K_{\max} M \log M + T \sqrt{M})$ |
| Space | $O(K_{\max} M + T)$ |

Brute force takes $O(T \cdot A B C)$, whereas divisor-block grouping keeps total work small across all $1000$ queries.
