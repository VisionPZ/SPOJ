# DCEPC804 — Totient Fever (SPOJ)

https://www.spoj.com/problems/DCEPC804/

## Problem

Each query gives integers `a`, `b`, `c`, and `k` defining a quadratic `f(x) = a * x^2 + b * x + c`. Print `Yes` if some real `x` yields `phi(f(x)) = k`, where `phi` is Euler's totient function (count of integers in `1..n` coprime to `n`). Print `No` otherwise.

The input starts with `T`, the number of queries. Each of the next `T` lines holds four space-separated integers `a`, `b`, `c`, and `k`. Print `T` lines, each containing `Yes` or `No`.

The table summarizes the statement bounds and judge limits.

| Parameter | Constraint |
| --- | --- |
| `T` | `1 <= T <= 100` |
| `a`, `b`, `c`, `k` | `1 <= a, b, c, k <= 10^6` |
| Discriminant | `b^2 >= 4 * a * c` |
| Time / Memory / Source | `1 s` / `1536 MB` / `50000 B` |

Every valid query satisfies `b^2 >= 4 * a * c`, keeping the minimum value of the parabola at or below zero.

Sample input:

```text
2
1 4 3 4
1 21 11 10
```

Sample output:

```text
Yes
Yes
```

## Idea

Think of building a target price from a tray of coins where each coin type can be used at most once. First, note that `b^2 >= 4 * a * c` forces the upward parabola `f(x)` to hit every positive integer `n`. The whole question reduces to whether some positive integer `n` has `phi(n) = k`.

We solve that with subset-product dynamic programming (DP, tracking reachable products) over the sorted divisors of `k`. Each candidate prime `p` with `(p - 1) | k` contributes one factor `p^(e - 1) * (p - 1)` for `e >= 1`. A naive totient sieve checks every integer up to roughly `5.54 * 10^6` and wastes work on unrelated numbers.

For each query, the program scans at most `240` divisors and reaches an exact answer without building a multi-million-entry table.

## Why It Works

1. Since `a > 0` and `b^2 >= 4 * a * c`, the quadratic minimum `(4 * a * c - b^2) / (4 * a)` is at most zero.
2. Because `f(x)` is continuous and grows to `+infinity`, it takes every real value `n >= 1` for some real `x`.
3. Thus a real root `x` exists if and only if some positive integer `n` satisfies `phi(n) = k`.
4. For `n = 1` or `n = 2`, `phi(n) = 1`; for every `n >= 3`, `phi(n)` is even, so odd `k > 1` always returns `No`.
5. For any prime factorization `n = prod p_i^(e_i)`, we have `phi(n) = prod p_i^(e_i - 1) * (p_i - 1)`.
6. Every factor `p_i - 1` must divide `k`, so only primes `p = d + 1` for divisors `d | k` can appear in `n`.
7. Trial primes up to `1009` (`1009^2 = 1018081 > 10^6 + 1`) factor `k` and test every candidate `d + 1` exactly.
8. Iterating over `prevCount` (entries added before the current prime) guarantees each prime `p` is picked at most once.

The table maps each formula term to its role in the DP.

| Term | Meaning |
| --- | --- |
| `trialPrimes` | Primes in `2..1009` used for factorization and primality checks |
| `divisors` | Sorted positive divisors of `k`, at most `240` entries for `k <= 10^6` |
| `validPrimes` | Primes `p` such that `(p - 1)` divides `k` |
| `startFactor` | Starting multiplier (`2` for `p = 2`, else `p - 1`) to skip the no-op factor `1` |
| `reachable` | Boolean flags marking divisors formed using primes processed so far |

Every state transition divides `k` by `baseValue` before testing `factorValue`, preventing 64-bit multiplication overflow.

Worked trace on `k = 4`, `k = 10`, and `k = 14`:

| Query `k` | Divisors | Candidate primes | Added products per prime | Result |
| --- | --- | --- | --- | --- |
| `4` | `[1, 2, 4]` | `[2, 3, 5]` | `p=2: [2, 4]` (stops early) | `Yes` (`phi(8) = 4`) |
| `10` | `[1, 2, 5, 10]` | `[2, 3, 11]` | `p=2: [2]`, `p=3: []`, `p=11: [10]` | `Yes` (`phi(11) = 10`) |
| `14` | `[1, 2, 7, 14]` | `[2, 3]` | `p=2: [2]`, `p=3: []` | `No` |

Both sample queries (`k = 4` and `k = 10`) reach `k` and print `Yes`, while `k = 14` stalls at `[1, 2]` and prints `No`.

## Code

Factor `targetTotient` using `trialPrimes` and sort its divisors for binary search.

```nim
proc collectDivisors(targetTotient: int64, trialPrimes: seq[int64], divisors: var seq[int64]) =
  divisors.setLen(0)
  divisors.add(1'i64)
  var remaining = targetTotient
  for primeVal in trialPrimes:
    if primeVal * primeVal > remaining:
      break
    if remaining mod primeVal == 0'i64:
      var powerCount = 0
      while remaining mod primeVal == 0'i64:
        remaining = remaining div primeVal
        inc powerCount
      let baseCount = divisors.len
      var factor = 1'i64
      for step in 1 .. powerCount:
        factor = factor * primeVal
        for baseIdx in 0 ..< baseCount:
          divisors.add(divisors[baseIdx] * factor)
  if remaining > 1'i64:
    let baseCount = divisors.len
    for baseIdx in 0 ..< baseCount:
      divisors.add(divisors[baseIdx] * remaining)
  sort(divisors, system.cmp[int64])
```

`baseCount` freezes the old list length so each prime power multiplies only earlier divisors. A leftover `remaining > 1` appends one last prime factor in `O(d(k))` steps.

Run the subset-product DP over `validPrimes`, guarding every multiplication with `limitValue div primeVal`.

```nim
  for primeVal in validPrimes:
    let prevCount = activeIndices.len
    let startFactor = if primeVal == 2'i64: 2'i64 else: primeVal - 1'i64
    for pos in 0 ..< prevCount:
      let baseValue = divisors[activeIndices[pos]]
      let limitValue = targetTotient div baseValue
      var factorValue = startFactor
      while factorValue <= limitValue:
        if limitValue mod factorValue == 0'i64:
          let nextValue = baseValue * factorValue
          if nextValue == targetTotient:
            return true
          let nextIndex = findDivisorIndex(divisors, nextValue)
          if not reachable[nextIndex]:
            reachable[nextIndex] = true
            activeIndices.add(nextIndex)
        if factorValue > limitValue div primeVal:
          break
        factorValue = factorValue * primeVal
```

Freezing `prevCount` keeps new additions out of the current prime loop so no prime is reused. Setting `startFactor = 2` for `primeVal == 2` skips the redundant multiplier `1`, and `nextValue == targetTotient` exits early.

Buffer output writes in 256 KiB blocks and flush once more after the loop ends.

```nim
proc flushBuffer(outputBuffer: var string, forceFlush: bool) =
  if outputBuffer.len > 0 and (forceFlush or outputBuffer.len >= flushBlockBytes):
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
```

Calling `setLen(0)` reuses one heap allocation across flushes. `main` reads all input into a single string, parses positive integers by index, and ignores `a`, `b`, and `c` after scanning them.

## Complexity

The table reports time and space bounds for `T <= 100`, `k <= 10^6`, divisor count `d = d(k) <= 240`, and `pi_s = 169` trial primes up to `1009`.

| Phase | Time | Space |
| --- | --- | --- |
| Trial prime sieve (`2..1009`) | `O(sqrt(k) log log sqrt(k))` | `O(sqrt(k))` |
| Factoring and sorting divisors | `O(pi_s + d log d)` | `O(d)` |
| Candidate prime filter | `O(d * pi_s)` | `O(d)` |
| Divisor subset-product DP | `O(d^2 log k)` | `O(d)` |
| Total for `T` queries | `O(T * (d * pi_s + d^2 log k))` | `O(sqrt(k) + d)` |

Reusing the four divisor buffers across queries keeps heap allocations constant regardless of `T`.

A naive totient sieve up to `5.54 * 10^6` runs in `O(M log log M)` time and `O(M)` memory, doing thousands of times more work when `T` is at most `100`.
