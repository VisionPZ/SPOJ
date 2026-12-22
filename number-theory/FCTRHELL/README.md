# FCTRHELL — Factor y Hell (SPOJ)

Problem URL: https://www.spoj.com/problems/FCTRHELL/

## Problem

Each query gives three integers `N`, `B`, and `E`. Compute how many trailing zeros `N!` has when written in base `B * 10^E`.

The first line holds the test count `T`. Each of the next `T` lines holds `N`, `B`, and `E`, separated by spaces. Print one integer per line with no extra text.

The table below lists the input bounds and judge limits.

| Item | Constraint or limit |
| --- | --- |
| Test cases `T` | `1 <= T < 2000` |
| Factorial argument `N` | `1 <= N < 10^1000` |
| Base multiplier `B` | `1 <= B < 10^9` |
| Power of ten `E` | `0 <= E < 10^9` |
| Excluded base | `(B, E) != (1, 0)` |
| Time limit | `3 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

These bounds allow up to 1000 decimal digits in both the input `N` and the printed answer.

Sample input:

```text
3
19 9 0
43 2 1
10000 100 10
```

Sample output:

```text
4
9
208
```

## Idea

Think of converting `N` into a prime base like packing coins into large rolls before counting. Compute the base-`p` digit sum `s_p(N)` with packed powers `p^m`. Then apply Legendre's identity `(N - s_p(N)) / (p - 1)`.

Sort prime factors of `B * 10^E` by descending weight `(p - 1) * e`. Skip any later prime whose lower bound cannot beat the current minimum. Naive division runs over 3300 passes for `p = 2`. Chunked conversion needs about 110 passes and skips most primes.

## Why It Works

1. A trailing zero in base `M = B * 10^E` appears once for every full copy of `M` that divides `N!`.
2. Factoring `M` splits exponents across primes. Primes `2` and `5` gain `E`, while every other prime `p | B` keeps `v_p(B)`.
3. The answer equals the smallest value of `floor(v_p(N!) / e_p)` over all prime powers `p^{e_p}` dividing `M`.
4. Legendre's formula equals `(N - s_p(N)) / (p - 1)`, where `s_p(N)` is the digit sum of `N` in base `p`.
5. Converting `N` from base `10^9` chunks into the largest power `p^m <= 9 * 10^9` keeps every intermediate value inside signed 64-bit integers.
6. For `p = 2`, converting into base `2^32` uses only bit shifts and masks, then sums set bits per word.
7. Since `1 <= s_p(N) <= (p - 1) * d_p(N)`, we get `v_p(N!) >= floor((N - 1) / (p - 1)) - d_bound`. Here `d_p(N)` is the base-`p` digit count.
8. If `prime >= 10`, then `d_p(N) <= decimalDigits`; for smaller primes, `d_p(N) <= 4 * decimalDigits` because `16 > 10`.
9. Whenever `floor((floor((N - 1) / (p - 1)) - d_bound) / e_p) >= best`, that prime cannot lower the minimum and is skipped safely.

This table defines every term used by the formula.

| Term | Meaning |
| --- | --- |
| `v_p(N!)` | Exponent of prime `p` in the factorization of `N!` |
| `s_p(N)` | Sum of digits of `N` written in base `p` |
| `e_p` | Exponent of prime `p` in `B * 10^E` |
| `bigBase` | Largest power `p^m <= 9 * 10^9` |
| `d_bound` | Safe upper bound on the base-`p` digit count of `N` |
| `weight` | `(p - 1) * e_p`, used to process the tightest prime first |

A factor with larger `weight` tends to give a smaller quotient, so checking it first strengthens the pruning bound.

The table below shows a worked trace for three cases, including an equal-weight tie.

| `N` | `B` | `E` | Prime `p` | `e_p` | `s_p(N)` | `v_p(N!)` | `floor(v_p(N!) / e_p)` | Answer |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `43` | `2` | `1` | `2` | `2` | `4` | `39` | `19` | `9` |
| `43` | `2` | `1` | `5` | `1` | `7` | `9` | `9` | `9` |
| `10000` | `100` | `10` | `2` | `12` | `5` | `9995` | `832` | `208` |
| `10000` | `100` | `10` | `5` | `12` | `4` | `2499` | `208` | `208` |
| `25` | `80` | `0` | `2` | `4` | `3` | `22` | `5` | `5` |
| `25` | `80` | `0` | `5` | `1` | `1` | `6` | `6` | `5` |

In the last row, `p = 2` and `p = 5` share weight `4`, yet `p = 2` wins because `s_2(25) > s_5(25)`.

## Code

Factoring adds `E` to the exponents of `2` and `5`, extracts remaining prime factors with a sieve to `31622`, and sorts by descending weight.

```nim
proc factorBase(basePart: int64; expTen: int64; factors: var array[12, Factor]; factorCount: var int) =
  factorCount = 0
  var remBase = basePart
  var expTwo = expTen
  while (remBase and 1'i64) == 0:
    remBase = remBase shr 1
    inc expTwo
  if expTwo > 0:
    factors[factorCount] = Factor(prime: 2'i64, exp: expTwo, weight: expTwo)
    inc factorCount
  var expFive = expTen
  while remBase mod 5'i64 == 0:
    remBase = remBase div 5'i64
    inc expFive
  if expFive > 0:
    factors[factorCount] = Factor(prime: 5'i64, exp: expFive, weight: expFive * 4'i64)
    inc factorCount
  var rem32 = int32(remBase)
  var pIdx = 0
  while pIdx < smallPrimeCount:
    let prime32 = smallPrimes[pIdx]
    if prime32 == 2'i32 or prime32 == 5'i32:
      inc pIdx
      continue
    if int64(prime32) * int64(prime32) > int64(rem32):
      break
    if rem32 mod prime32 == 0'i32:
      var expVal = 0'i64
      while rem32 mod prime32 == 0'i32:
        rem32 = rem32 div prime32
        inc expVal
      let prime64 = int64(prime32)
      factors[factorCount] = Factor(prime: prime64, exp: expVal, weight: (prime64 - 1'i64) * expVal)
      inc factorCount
    inc pIdx
  if rem32 > 1'i32:
    let prime64 = int64(rem32)
    factors[factorCount] = Factor(prime: prime64, exp: 1'i64, weight: prime64 - 1'i64)
    inc factorCount
  for idx in 1 ..< factorCount:
    let key = factors[idx]
    var pos = idx - 1
    while pos >= 0 and factors[pos].weight < key.weight:
      factors[pos + 1] = factors[pos]
      dec pos
    factors[pos + 1] = key
```

The sieve holds 3401 primes, so trial division finishes in at most 3401 checks per query. At most 10 distinct primes can divide `B * 10^E`, so the fixed 12-slot array never overflows.

Packed base conversion computes `s_p(N)` using bit shifts for `p = 2` and `bigBase <= 9 * 10^9` for every odd prime.

```nim
proc digitSumBaseP(num: BigNum; prime: int64): int64 =
  if prime == 2'i64:
    var binLimbs: array[128, int64]
    var binCount = 0
    var idx = num.count - 1
    while idx >= 0:
      var carry = num.limbs[idx]
      for pos in 0 ..< binCount:
        let combined = binLimbs[pos] * ChunkBase + carry
        binLimbs[pos] = combined and 0xFFFFFFFF'i64
        carry = combined shr 32
      while carry > 0:
        binLimbs[binCount] = carry and 0xFFFFFFFF'i64
        inc binCount
        carry = carry shr 32
      dec idx
    var total = 0'i64
    for pos in 0 ..< binCount:
      var word = uint32(binLimbs[pos])
      while word != 0'u32:
        word = word and (word - 1'u32)
        inc total
    return total

  var bigBase = prime
  var groupSize = 1
  let limit = MaxBigBase div prime
  while bigBase <= limit:
    bigBase = bigBase * prime
    inc groupSize

  var baseLimbs: array[256, int64]
  var baseCount = 0
  var idx = num.count - 1
  while idx >= 0:
    var carry = num.limbs[idx]
    for pos in 0 ..< baseCount:
      let combined = baseLimbs[pos] * ChunkBase + carry
      baseLimbs[pos] = combined mod bigBase
      carry = combined div bigBase
    while carry > 0:
      baseLimbs[baseCount] = carry mod bigBase
      inc baseCount
      carry = carry div bigBase
    dec idx

  var total = 0'i64
  if groupSize == 1:
    for pos in 0 ..< baseCount:
      total += baseLimbs[pos]
  else:
    for pos in 0 ..< baseCount:
      var limb = baseLimbs[pos]
      while limb > 0:
        total += limb mod prime
        limb = limb div prime
  return total
```

Because `bigBase * ChunkBase - 1` stays below `9 * 10^18`, `combined` never overflows signed 64-bit integers. For `N < 10^1000`, `baseCount` never exceeds 201 and `binCount` never exceeds 104.

The pruning loop handles `N < 10^18` directly in 64-bit integers and skips dominated primes for huge `N`.

```nim
  let firstPrime = factors[0].prime
  let firstExp = factors[0].exp
  let firstSum = digitSumBaseP(num, firstPrime)
  discard subSmall(num, firstSum, temp)
  divSmall(temp, firstPrime - 1'i64, quot)
  divSmall(quot, firstExp, best)

  for idx in 1 ..< factorCount:
    let prime = factors[idx].prime
    let expVal = factors[idx].exp
    let digitBound = (if prime >= 10'i64: int64(decimalDigits) else: int64(decimalDigits) * 4'i64)
    discard subSmall(num, 1'i64, temp)
    divSmall(temp, prime - 1'i64, quot)
    if subSmall(quot, digitBound, lowerQuot):
      divSmall(lowerQuot, expVal, lowerVal)
      if compareBig(lowerVal, best) >= 0:
        continue
    let digitSum = digitSumBaseP(num, prime)
    discard subSmall(num, digitSum, temp)
    divSmall(temp, prime - 1'i64, quot)
    divSmall(quot, expVal, cand)
    if compareBig(cand, best) < 0:
      best = cand
```

Subtracting `digitBound` from `floor((N - 1) / (p - 1))` guarantees a lower bound on `v_p(N!)`. Every prime with `lowerVal >= best` is skipped without running base conversion.

Input and output use fixed 256 KiB buffers (`InputBufSize = 1 shl 18`, `OutputBufSize = 1 shl 18`). A hand scanner skips all ASCII whitespace, strips leading zeros from `N`, and writes each answer with one final buffer flush.

## Complexity

Let `D <= 1000` be the digit length of `N`, and `L = ceil(D / 9) <= 112` its base-`10^9` limb count. Let `pi(sqrt(B)) <= 3401` be the sieve prime count.

| Phase | Time | Space |
| --- | --- | --- |
| Prime sieve to `sqrt(10^9)` | `O(sqrt(B) log log B)` | `O(sqrt(B))` |
| Factoring `B * 10^E` per query | `O(pi(sqrt(B)))` | `O(1)` |
| Lower-bound check per prime | `O(L)` | `O(L)` |
| Base-`p^m` digit sum per kept prime | `O(L^2)` | `O(L)` |
| Buffered I/O | `O(D)` per query | `O(1)` (two 256 KiB buffers) |
| Total per query | `O(pi(sqrt(B)) + k * L^2)` | `O(sqrt(B) + L)` |

Here `k` is the number of non-pruned primes, usually 1 and rarely more than 2 or 3. Repeating division by `p` on a 1000-digit integer instead takes `O(D * L)` steps per prime, over 30 times slower when `p` is small.

Overall time scales linearly in `T` with constant memory under 1 MiB.
