# AMR10I — Dividing Stones (SPOJ)

https://www.spoj.com/problems/AMR10I/

## Problem

Split `N` stones into positive integer piles and multiply the pile sizes modulo `P`. Count how many distinct remainders this product can produce.

Each input block defines the bounds below.

| Field | Range | Meaning |
| :--- | :--- | :--- |
| `T` | `1` to `20` | Test cases per run |
| `N` | `2` to `70` | Stone count to split |
| `P` | `2` to `10^9` | Modulus for the product |

Each output line prints one integer: the count of distinct remainders modulo `P`.

## Idea

Split every composite pile into its prime factors and drop all piles of size `1`. For `N = 70`, only `55090` products have prime-factor sum at most `N`, versus `4087968` partitions. Each query reduces those `55090` products modulo `P` in linear time and counts distinct remainders.

## Why It Works

For integers `a, b >= 2`, `(a-1)(b-1) >= 1` implies `a+b <= a*b`. Splitting a composite pile `a*b` into `a` and `b` keeps the product and never raises the sum. Repeated splitting turns every partition into a prime-factor multiset with sum at most `N`.

The converse holds as well. Take any positive integer `x` whose prime factors sum to `s <= N` with multiplicity. List those prime factors as piles and add `N - s` piles of size `1` to reach sum `N` and product `x`.

The table below lists all reachable products for `N = 5` by prime-factor sum `sumIndex`.

| `sumIndex` | Reachable products | Cumulative count |
| :--- | :--- | :--- |
| `0` | `1` | `1` |
| `1` | none | `1` |
| `2` | `2` | `2` |
| `3` | `3` | `3` |
| `4` | `2 * 2 = 4` | `4` |
| `5` | `5`, `2 * 3 = 6` | `6` |

For `N = 5` and `P = 1000`, all six remainders differ, so the answer is `6`.

For `N = 5` and `P = 4`, the remainders are `{1, 2, 3, 0, 1, 2}`, leaving `4` distinct values. Sweeping `primes` upward and `sumIndex` downward attaches each prime with its full exponent once, so `products` has zero duplicates.

## Code

The full program sits in [solution.nim](solution.nim).

Build the duplicate-free product table grouped by prime-factor sum:

```nim
  let primes = buildPrimes(maxStones)
  var countBySum: array[0..MaxStoneLimit, int]
  countBySum[0] = 1
  for prime in primes:
    for sumIndex in prime .. maxStones:
      countBySum[sumIndex] += countBySum[sumIndex - prime]

  var sumStart: array[0..MaxStoneLimit, int]
  var sumEnd: array[0..MaxStoneLimit, int]
  var cursor: array[0..MaxStoneLimit, int]
  var totalProducts = 0
  for sumIndex in 0 .. maxStones:
    sumStart[sumIndex] = totalProducts
    cursor[sumIndex] = totalProducts
    totalProducts += countBySum[sumIndex]
    sumEnd[sumIndex] = totalProducts

  var products = newSeq[int64](totalProducts)
  products[0] = 1'i64
  cursor[0] = 1
  for prime in primes:
    for sumIndex in countdown(maxStones, prime):
      var factor: int64 = prime
      var cost = prime
      var writeIndex = cursor[sumIndex]
      while cost <= sumIndex:
        let prevSum = sumIndex - cost
        let prevStart = sumStart[prevSum]
        let prevEnd = cursor[prevSum]
        for readIndex in prevStart ..< prevEnd:
          products[writeIndex] = products[readIndex] * factor
          inc writeIndex
        factor *= prime
        cost += prime
      cursor[sumIndex] = writeIndex
```

`countBySum` computes exact bucket sizes before allocating `products`.
`sumStart` and `sumEnd` map every `stoneCount` prefix to `0 ..< itemCount`.
`countdown(maxStones, prime)` reads only smaller sums from earlier primes, preventing duplicate factorizations.
The largest product for `N = 70` fits inside `int64`.

Count small moduli directly with a generation-stamped array:

```nim
    if modulus <= DirectModLimit:
      inc currentStamp
      var distinctCount = 0
      for i in 0 ..< itemCount:
        let prod = products[i]
        let remainder = if prod < modulus64: int32(prod) else: int32(prod mod modulus64)
        if seenStamp[remainder] != currentStamp:
          seenStamp[remainder] = currentStamp
          inc distinctCount
          if distinctCount == modulus:
            break
      appendIntLine(distinctCount)
```

`currentStamp` resets `seenStamp` logically in constant time per query.
Checking `prod < modulus64` skips division when the product already lies below `modulus`.
Stopping when `distinctCount == modulus` exits early once every possible remainder appears.

Sort large moduli deterministically with a 10-bit LSD radix sort:

```nim
      for i in 0 ..< itemCount:
        let prod = products[i]
        let remainder = if prod < modulus64: int32(prod) else: int32(prod mod modulus64)
        workA[i] = remainder
        inc count0[remainder and RadixMask]
        inc count1[(remainder shr 10) and RadixMask]
        if needThirdPass:
          inc count2[(remainder shr 20) and RadixMask]
```

Counting all radix histograms in one loop avoids extra passes over `products`.
Values below `ThirdPassThreshold` need two 10-bit passes; larger values up to `10^9` need three.
After sorting, adjacent comparisons count distinct remainders with no hash-collision risk.

## Complexity

Let `M` be the largest `N` across queries and `S` be the count of reachable products up to `M`.

| Metric | Bound | Notes |
| :--- | :--- | :--- |
| Precomputation time | `O(S)` | Each unique product is written once |
| Query time | `O(T * S)` | Stamp array for small `P`, radix sort for large `P` |
| Space | `O(S + min(P, DirectModLimit))` | Flat `products` slice plus reusable buffers |

For `M = 70`, `S` is `55090`, so all queries finish in a small fraction of the time limit.
