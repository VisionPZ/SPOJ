# PSTR — Number of Prime Strings (SPOJ)

https://www.spoj.com/problems/PSTR/

## Problem

A string is prime when no shorter block repeats to build the whole string.
Given `T` queries of alphabet size `K` (`1 <= K <= 26`) and length `N` (`1 <= N <= 1000000`), count prime strings modulo `1000000007`.

Letters from the first `K` English characters may stay unused.
The judge supplies about `10000` queries per file.

## Idea

Every string of length `N` has one shortest repeating period `d` that divides `N`.
Its prefix of length `d` is a prime string, so `K^N` equals the sum of `f(K, d)` over all divisors `d` of `N`.

Mobius inversion turns that sum around: `f(K, N) = sum_{d | N} mu(d) * K^(N / d) mod 1000000007`.
Only square-free divisors `d` have nonzero `mu(d)`.

A linear sieve computes the smallest prime factor `spf` up to the largest `N` in the input.
Each `N <= 1000000` has at most `7` distinct prime factors, so at most `128` square-free divisors appear.

To compute `K^e mod 1000000007` in constant time, split `e` into `10`-bit low and high parts: `K^e = powHigh[K][e shr 10] * powLow[K][e and 1023]`.
The program builds power tables only for alphabet sizes `K >= 2` that appear with `N > 1`.

## Why It Works

For `N = 1`, no string splits into two or more equal parts, so `f(K, 1) = K`.
For `K = 1` and `N > 1`, the single string repeats its first letter, so `f(1, N) = 0`.

For `K >= 2` and `N > 1`, consider every subset of the distinct prime factors of `N`.
Even-sized subsets contribute `+K^(N / d)` and odd-sized subsets contribute `-K^(N / d)`.

Initialize `posTerms = [N]` and `negTerms = []`.
Each new prime `p` adds `negTerms[j] / p` to `posTerms` and `posTerms[j] / p` to `negTerms`.
That loop builds each square-free quotient once with the right sign and skips repeated primes.

Each table lookup multiplies two `int32` residues into `int64` and takes the modulus before adding to `posSum` or `negSum`.
At most `64` terms enter each sum, so `posSum` and `negSum` stay below `6.5e10` and cannot overflow `int64`.
A single remainder and negative adjustment map `posSum - negSum` into `[0, 1000000006]`.

## Code

The linear sieve fills `spf` for all integers up to the maximum query length.

```nim
proc buildSpf(limit: int): seq[int32] =
  var spf = newSeq[int32](limit + 1)
  var primes = newSeq[int32](0)
  var i = 2
  while i <= limit:
    if spf[i] == 0:
      spf[i] = int32(i)
      primes.add(int32(i))
    let curSpf = int(spf[i])
    var j = 0
    while j < primes.len:
      let prime = int(primes[j])
      if prime > curSpf:
        break
      if int64(i) * int64(prime) > int64(limit):
        break
      spf[i * prime] = int32(prime)
      inc j
    inc i
  result = spf
```

The power table builder precomputes `1024` low powers and `1024`-step high powers modulo `1000000007`.

```nim
proc buildPowerTable(alpha: int; maxHigh: int) =
  let base = int64(alpha)
  powLow[alpha][0] = 1
  for i in 1 ..< BlockSize:
    powLow[alpha][i] = int32((int64(powLow[alpha][i - 1]) * base) mod Modulus)
  let stepPower = (int64(powLow[alpha][BlockMask]) * base) mod Modulus
  powHigh[alpha][0] = 1
  for i in 1 .. maxHigh:
    powHigh[alpha][i] = int32((int64(powHigh[alpha][i - 1]) * stepPower) mod Modulus)
  alphaReady[alpha] = true
```

Each query expands distinct prime factors into signed divisor lists and sums the modular powers.

```nim
proc countPrimeStrings(alpha: int; length: int; spf: seq[int32]): int64 =
  if length == 1:
    return int64(alpha)
  if alpha == 1:
    return 0
  var factors: array[8, int]
  var factorCount = 0
  var temp = length
  while temp > 1:
    let prime = int(spf[temp])
    factors[factorCount] = prime
    inc factorCount
    while temp mod prime == 0:
      temp = temp div prime
  var posTerms: array[64, int32]
  var negTerms: array[64, int32]
  posTerms[0] = int32(length)
  var posCount = 1
  var negCount = 0
  for i in 0 ..< factorCount:
    let prime = factors[i]
    let prevPos = posCount
    let prevNeg = negCount
    for j in 0 ..< prevNeg:
      posTerms[posCount] = int32(int(negTerms[j]) div prime)
      inc posCount
    for j in 0 ..< prevPos:
      negTerms[negCount] = int32(int(posTerms[j]) div prime)
      inc negCount
  var posSum: int64 = 0
  for i in 0 ..< posCount:
    let exponent = int(posTerms[i])
    posSum += (int64(powHigh[alpha][exponent shr BlockShift]) *
               int64(powLow[alpha][exponent and BlockMask])) mod Modulus
  var negSum: int64 = 0
  for i in 0 ..< negCount:
    let exponent = int(negTerms[i])
    negSum += (int64(powHigh[alpha][exponent shr BlockShift]) *
               int64(powLow[alpha][exponent and BlockMask])) mod Modulus
  var answer = (posSum - negSum) mod Modulus
  if answer < 0:
    answer += Modulus
  result = answer
```

## Complexity

The table below lists time and memory costs for `M = max(N) <= 1000000`, `U <= 26` distinct alphabet sizes used, and `T` queries.

| Phase | Time | Space |
| --- | --- | --- |
| Read input | `O(T)` | `O(T)` |
| Build `spf` sieve | `O(M)` | `O(M)` |
| Build power tables | `O(U * (1024 + M / 1024))` | `O(U * (1024 + M / 1024))` |
| Answer all queries | `O(T * 2^omega(N))` | `O(1)` |

Here `omega(N) <= 7` for `N <= 1000000`, so every query performs at most `128` lookups and `128` modular products.
