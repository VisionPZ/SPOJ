# PRIME — Factorial factorisation (SPOJ)

Problem URL: https://www.spoj.com/problems/PRIME/

## Problem

You receive one integer $n$ with $2 \le n \le 1000$. Express $n!$ as a product of smaller factorials $a_1! \cdot a_2! \cdots a_k!$ with $2 \le a_i < n$.

Minimize the number of terms $k$. Print the terms in non-decreasing order using the format `n! = a1! * a2! * ... * ak!`, or print `No solution`.

## Idea

If $n$ is prime, no factorial below $n$ contains the prime factor $n$. The answer is `No solution`.

For composite $n \ge 4$, let $p$ be the largest prime strictly below $n$. Every valid product contains one term $m \in [p, n - 1]$.

The remaining factorials multiply to $Q = n! / m! = (m + 1)(m + 2) \cdots n$. We try each $m$ from $n - 1$ down to $p$ and track prime exponents of $Q$ for primes up to $45$.

A depth-first search subtracts Legendre factorial exponent vectors to minimize the term count.

## Why It Works

By Bertrand's postulate, every composite $n \ge 4$ has a prime $p$ with $n / 2 < p < n$. Thus $p$ divides $n!$ once, and every valid factorization includes one term $m$ in $[p, n - 1]$.

All remaining terms stay below $p$. For $n \le 1000$, the largest prime gap $n - p$ is $19$ at $n = 906, p = 887$.

Thus $Q \le 1000^{19} < 10^{57} < 46!$. If $m + 1$ has any prime factor above $45$, no smaller $m$ can succeed, so the loop stops.

For every factorial $a!$, Legendre's formula gives non-increasing prime exponents: $v_2(a!) \ge v_3(a!) \ge v_5(a!) \ge \cdots$. The search prunes any non-monotone exponent vector immediately.

Choosing a larger $m$ first can miss a shorter product, such as $16! = 2! \cdot 5! \cdot 14!$ instead of $16! = (2!)^4 \cdot 15!$. Checking every $m$ in $[p, n - 1]$ guarantees the minimum term count.

## Code

The search tracks the largest remaining prime, checks a lower bound on remaining terms, and enforces non-increasing exponents:

```nim
proc searchTerms(rem: ExpVec, maxAllowed: int, curLen: int) =
  var topIdx = SmallCount - 1
  while topIdx >= 0 and rem[topIdx] == 0:
    dec topIdx
  if topIdx < 0:
    if curLen < bestLen:
      bestLen = curLen
      for i in 0 ..< curLen:
        bestTerms[i] = curTerms[curLen - 1 - i]
    return
  if curLen + 1 >= bestLen:
    return
  let topPrime = SmallPrimes[topIdx]
  if topPrime > maxAllowed:
    return
  var upper = maxAllowed
  if topIdx + 1 < SmallCount and upper >= SmallPrimes[topIdx + 1]:
    upper = SmallPrimes[topIdx + 1] - 1
  let capPerTerm = factExp[upper][topIdx]
  if capPerTerm == 0:
    return
  let minNeed = (rem[topIdx] + capPerTerm - 1) div capPerTerm
  if curLen + minNeed >= bestLen:
    return
  var nextRem: ExpVec
  for cand in countdown(upper, topPrime):
    var fits = true
    for idx in 0 .. topIdx:
      let diff = rem[idx] - factExp[cand][idx]
      if diff < 0:
        fits = false
        break
      nextRem[idx] = diff
    if not fits:
      continue
    for idx in topIdx + 1 ..< SmallCount:
      nextRem[idx] = 0
    if not isMonotone(nextRem):
      continue
    curTerms[curLen] = cand
    searchTerms(nextRem, cand, curLen + 1)
```

The solver sieves primes up to $n$, tests each valid $m$ down to $p$, and stops early when it finds a two-term factorization:

```nim
  for largest in countdown(n - 1, prevPrime):
    if not addFactorization(largest + 1, curExp):
      break
    if not isMonotone(curExp):
      continue
    curTerms[0] = largest
    searchTerms(curExp, maxSmall, 1)
    if bestLen == 2:
      break
```

## Complexity

The table lists bounds using input $n$, prime gap $g = n - p$, and prime count $P = 14$.

| Phase | Time | Space |
| --- | --- | --- |
| Sieve and Legendre table | $O(n \log \log n + P \cdot 45)$ | $O(n + P \cdot 45)$ |
| Factoring $Q$ across $m \in [p, n - 1]$ | $O(g \cdot P)$ | $O(P)$ |
| Exponent-vector search | $O(\text{valid states} \cdot P)$ | $O(\text{MaxTerms} \cdot P)$ |

Across all $n \le 1000$, at most $77$ candidate pairs $(n, m)$ survive the prime bound, so runtime stays below one millisecond.
