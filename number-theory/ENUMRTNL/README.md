# ENUMRTNL — Enumeration of rationals (SPOJ)

https://www.spoj.com/problems/ENUMRTNL/

## Problem

List every reduced fraction $p / q$ strictly between $0$ and $1$ ($\gcd(p, q) = 1$).
Sort the list by sum $s = p + q$ ascending, then by fraction value ascending.
Given a 1-based position $N$, print the numerator $p$ and denominator $q$ of the $N$-th fraction.

The first line holds $T$, the number of queries.
Each of the next $T$ lines holds one positive integer $N$.
For each query, print two space-separated integers `p q` on its own line.

This table lists the statement bounds and judge limits.

| Field | Value |
| --- | --- |
| Queries $T$ | $T \le 1000$ |
| Position $N$ | $1 \le N \le 10^{11}$ |
| Time limit | $1000$ ms |
| Memory limit | $1536$ MB |
| Source limit | $50000$ B |

The statement bounds keep $p + q$ at or below $811156$.

Sample input:

```text
2
3
6
```

Sample output:

```text
1 4
1 6
```

## Idea

Imagine sorting cards into shelves by total weight $s = p + q$, then jumping straight to the right shelf and slot.
A precomputed table of Euler's totient $\varphi(s)$ (the count of integers in $[1, s]$ coprime to $s$) gives every shelf size.
Binary search picks the shelf $s$ in $O(\log S)$ steps, where $S \le 811156$ is the maximum needed sum.

Inside shelf $s$, a second binary search finds the $k$-th numerator coprime to $s$.
Each probe counts coprime integers up to a candidate using inclusion-exclusion (alternating sums over subsets of prime factors of $s$).
A naive scan over fractions checks up to $10^{11}$ pairs per query, while this method answers each query in microseconds.

## Why It Works

Four facts make both jumps exact.

1. For fixed $s = p + q$, we have $q = s - p$, so $\gcd(p, q) = \gcd(p, s)$.
2. For $s\ge3$, coprime values in $[1,s-1]$ pair as $(p,s-p)$ with $p<s-p$.
   Each shelf holds exact count $\varphi(s)/2$.
3. As $p$ rises with $s$ fixed, $q = s - p$ falls, so $p / q$ strictly rises.
   Order by fraction value matches order by numerator $p$ ascending.
4. To count integers in $[1,m]$ coprime to $s$, sum $\mu(d)\lfloor m/d\rfloor$ over square-free divisors $d$ of $s$.

This table summarizes the formulas used by the program.

| Quantity | Formula | Role |
| --- | --- | --- |
| Shelf size | $\varphi(s) / 2$ | Reduced fractions with $p + q = s$ |
| Cumulative count | $\sum_{k=3}^{s} \varphi(k) / 2$ | Index of last fraction on shelf $s$ |
| Shelf rank | $N - \text{prefix}[s - 1]$ | 1-based offset inside shelf $s$ |
| Upper bound | $\lfloor (s - 1) / 2 \rfloor$ | Largest possible numerator $p < q$ |
| Coprime count | $\sum_{d \mid \text{rad}(s)} \mu(d) \lfloor m / d \rfloor$ | Integers in $[1, m]$ coprime to $s$ |

Every shelf size stays exact using integer arithmetic alone.

The first seven shelves show how cumulative counts map positions $N$ to fractions.

| Shelf $s$ | $\varphi(s)$ | Size $\varphi(s)/2$ | Positions | Fractions |
| --- | --- | --- | --- | --- |
| $3$ | $2$ | $1$ | $1$ | `1/2` |
| $4$ | $2$ | $1$ | $2$ | `1/3` |
| $5$ | $4$ | $2$ | $3..4$ | `1/4, 2/3` |
| $6$ | $2$ | $1$ | $5$ | `1/5` |
| $7$ | $6$ | $3$ | $6..8$ | `1/6, 2/5, 3/4` |
| $8$ | $4$ | $2$ | $9..10$ | `1/7, 3/5` |
| $9$ | $6$ | $3$ | $11..13$ | `1/8, 2/7, 4/5` |

Position $6$ lands on shelf $7$ at rank $6 - 5 = 1$, which gives `1/6`.

For a composite example, take shelf $s = 30$ with prime factors $\{2, 3, 5\}$ and rank $3$.
Its upper bound is $\lfloor 29 / 2 \rfloor = 14$, and its coprime numerators are `[1, 7, 11, 13]`.

Probing $m=7$ gives $7-(3+2+1)+(1+0+0)=2$, which is below $3$.
Probing $m=11$ gives $11-(5+3+2)+(1+1+0)=3$, so binary search picks $11$ and prints `11 19`.

## Code

Bulk input and hand digit scanner read every query without token splitting.

```nim
proc readNextInt64(inputData: string, scanPos: var int): int64 =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc scanPos
  var value: int64 = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int64(int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = value
```

The first loop skips spaces, tabs, and line breaks.
The second loop accumulates decimal digits in `int64`, supporting $N$ up to $10^{11}$.
Total cost is linear in input bytes.

Table construction computes `smallestPrimeFactor`, `totient`, and `prefixCount` in one pass up to `sieveLimit`.

```nim
proc buildTables(
  sieveLimit: int,
  smallestPrimeFactor: var seq[int32],
  prefixCount: var seq[int64]
) =
  smallestPrimeFactor = newSeq[int32](sieveLimit + 1)
  var totient = newSeq[int32](sieveLimit + 1)
  prefixCount = newSeq[int64](sieveLimit + 1)
  for candidate in 2..sieveLimit:
    if smallestPrimeFactor[candidate] == 0:
      smallestPrimeFactor[candidate] = int32(candidate)
      if candidate <= sieveLimit div candidate:
        var multiple = candidate * candidate
        while multiple <= sieveLimit:
          if smallestPrimeFactor[multiple] == 0:
            smallestPrimeFactor[multiple] = int32(candidate)
          multiple += candidate
  totient[1] = 1
  var runningTotal: int64 = 0
  for value in 2..sieveLimit:
    let prime = int(smallestPrimeFactor[value])
    if prime == value:
      totient[value] = int32(value - 1)
    else:
      let reduced = value div prime
      if int(smallestPrimeFactor[reduced]) == prime:
        totient[value] = totient[reduced] * int32(prime)
      else:
        totient[value] = totient[reduced] * int32(prime - 1)
    if value >= 3:
      runningTotal += int64(totient[value] shr 1)
      prefixCount[value] = runningTotal
```

Checking `candidate <= sieveLimit div candidate` prevents squaring overflow.
`totient[value] shr 1` divides by $2$ safely because $\varphi(s)$ is even for all $s \ge 3$.
`runningTotal` uses `int64` because cumulative counts reach $10^{11}$.

Shelf lookup finds the smallest $s$ with `prefixCount[s] >= targetRank`.

```nim
proc findGroupSum(prefixCount: seq[int64], maxSum: int, targetRank: int64): int32 =
  var low = 3
  var high = maxSum
  while low < high:
    let mid = low + ((high - low) shr 1)
    if prefixCount[mid] >= targetRank:
      high = mid
    else:
      low = mid + 1
  result = int32(low)
```

Using `low + ((high - low) shr 1)` avoids midpoint overflow.
The loop terminates in $\lceil \log_2(\text{maxSum}) \rceil \le 20$ steps.

Numerator lookup builds signed square-free divisors up to `upperBound`, then binary searches for `rankInGroup`.

```nim
proc findNumerator(
  groupSum: int32,
  rankInGroup: int32,
  smallestPrimeFactor: seq[int32]
): int32 =
  if rankInGroup == 1:
    return 1
  let upperBound = (groupSum - 1) div 2
  var primeFactors: array[maxDistinctPrimes, int32]
  var factorCount = 0
  var remaining = groupSum
  while remaining > 1:
    let prime = smallestPrimeFactor[remaining]
    primeFactors[factorCount] = prime
    inc factorCount
    while remaining mod prime == 0:
      remaining = remaining div prime
  var posDivisors: array[maxInclusionTerms, int32]
  var negDivisors: array[maxInclusionTerms, int32]
  var posCount = 1
  var negCount = 0
  posDivisors[0] = 1
  for factorIdx in 0..<factorCount:
    let prime = primeFactors[factorIdx]
    let limit = upperBound div prime
    let prevPos = posCount
    let prevNeg = negCount
    for posIdx in 0..<prevPos:
      let divisor = posDivisors[posIdx]
      if divisor <= limit:
        negDivisors[negCount] = divisor * prime
        inc negCount
    for negIdx in 0..<prevNeg:
      let divisor = negDivisors[negIdx]
      if divisor <= limit:
        posDivisors[posCount] = divisor * prime
        inc posCount
  var low = rankInGroup
  var high = upperBound
  while low < high:
    let mid = low + ((high - low) shr 1)
    var coprimeCount = mid
    for posIdx in 1..<posCount:
      coprimeCount += mid div posDivisors[posIdx]
    for negIdx in 0..<negCount:
      coprimeCount -= mid div negDivisors[negIdx]
    if coprimeCount >= rankInGroup:
      high = mid
    else:
      low = mid + 1
  result = low
```

Splitting divisors into `posDivisors` and `negDivisors` removes sign branches inside the search loop.
Checking `divisor <= limit` skips products past `upperBound` and avoids multiplication overflow.
Every $s \le 811156$ has at most $7$ distinct prime factors, so at most $128$ divisors exist.

## Complexity

Let $S$ be the largest sum needed for $\max(N)$, and let $\omega(s)$ be the count of distinct prime factors of $s$.

This table gives the time and space cost of each phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | $O(\text{input bytes})$ | $O(T + \text{input bytes})$ |
| Build SPF, totient, prefix tables | $O(S \log \log S)$ | $O(S)$ |
| Shelf binary search (per query) | $O(\log S)$ | $O(1)$ |
| Numerator search (per query) | $O(2^{\omega(s)} \log s)$ | $O(2^{\omega(s)})$ |
| Buffered output | $O(\text{output bytes})$ | $O(1)$ |
| Total | $O(S \log \log S + T \cdot 2^{\omega_{\max}} \log S)$ | $O(S + T)$ |

For $N \le 10^{11}$, we have $S \le 811156$ and $\omega_{\max} \le 7$, so $2^{\omega_{\max}} \le 128$.

By contrast, generating fractions one by one takes $O(N)$ time, which exceeds $10^{11}$ steps.
This design replaces enumeration with a compact table and two logarithmic searches.
