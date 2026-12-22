# TABLE — Crash's number table (SPOJ)

Source: https://www.spoj.com/problems/TABLE/

## Problem

An `N` by `M` grid stores `lcm(i, j)` at row `i` and column `j`. Rows satisfy `1 <= i <= N`, and columns satisfy `1 <= j <= M`. Return the sum of all cells modulo `20101009`.

Input gives two positive integers `N` and `M` with `N, M <= 10^7`. Output prints one integer on a line, followed by a newline.

This table shows the `4` by `5` sample grid of `lcm(i, j)` values.

| `i \ j` | `1` | `2` | `3` | `4` | `5` | Row sum |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `1` | `1` | `2` | `3` | `4` | `5` | `15` |
| `2` | `2` | `2` | `6` | `4` | `10` | `24` |
| `3` | `3` | `6` | `3` | `12` | `15` | `39` |
| `4` | `4` | `4` | `12` | `4` | `20` | `44` |

The four row sums add to `15 + 24 + 39 + 44 = 122`.

## Idea

Group pairs `(i, j)` by `d = gcd(i, j)`. After pulling `d` out, the remaining pairs are coprime and weighted by `i * j`.

Apply Mobius inversion to the coprime condition and merge `D = d * k` into one index. The full sum collapses into one outer harmonic loop:

`S(N, M) = sum_{D=1..min(N,M)} g(D) * T(floor(N / D)) * T(floor(M / D)) (mod 20101009)`

Here `T(x) = x * (x + 1) / 2` and `g(D) = D * prod_{p | D} (1 - p)`. The prefix sum `G(x) = sum_{D=1..x} g(D)` obeys a Dirichlet identity:

`G(x) = T(x) - sum_{d=2..x} d^2 * G(floor(x / d)) (mod 20101009)`

A linear sieve fills `G(x)` for all `x <= 100000`. Recursive division blocking computes any larger `G(x)` from smaller quotients in sub-linear time.

## Why It Works

For every prime power `p^e` with `e >= 1`, `g(p^e) = p^e * (1 - p)`. Convolving `g` with `f(n) = n^2` yields a telescoping sum:

`(g * f)(p^e) = p^(2e) + sum_{t=1..e} p^t * (1 - p) * p^(2(e-t)) = p^e`

Both `g` and `f` are multiplicative, so `(g * f)(n) = n` for every positive integer `n`. Summing both sides from `1` to `x` and grouping by `d` gives `sum_{d=1..x} d^2 * G(floor(x / d)) = T(x)`.

Isolating the `d = 1` term produces the recurrence for `G(x)`. Because `floor(x / d)` takes at most `2 * sqrt(x)` distinct values, grouping equal quotients turns the sum into a short loop over square-sum bands.

Since `20101009` is prime, `3` has the modular inverse `13400673`. Therefore `squareSum(count)` computes `sum_{i=1..count} i^2 mod MOD` in constant time without division.

For any quotient `value > sieveLimit` of `base`, the inequality `sieveLimit > sqrt(base)` makes `base / value` injective. Memoizing by `base / value` avoids a hash map and keeps array lookup constant-time.

This table traces the outer blocks for the `4` by `5` sample.

| `left..right` | `qRows` | `qCols` | `T(qRows) * T(qCols)` | `G(right) - G(left - 1)` | Contribution |
| --- | ---: | ---: | ---: | ---: | ---: |
| `1..1` | `4` | `5` | `10 * 15 = 150` | `1 - 0 = 1` | `150` |
| `2..2` | `2` | `2` | `3 * 3 = 9` | `-1 - 1 = -2` | `-18` |
| `3..3` | `1` | `1` | `1 * 1 = 1` | `-7 - (-1) = -6` | `-6` |
| `4..4` | `1` | `1` | `1 * 1 = 1` | `-11 - (-7) = -4` | `-4` |

The block contributions sum to `150 - 18 - 6 - 4 = 122`.

## Code

Role: `buildSieve` computes `factorTable[i]` and its weighted prefix sum `prefixSum[i]` up to `limit`.

```cpp
static void buildSieve(int limit) {
  sieveLimit = limit;
  std::vector<int> primes;
  primes.reserve(limit / 10 + 16);
  factorTable[1] = 1;
  for (int i = 2; i <= limit; ++i) {
    if (!isComposite[i]) {
      primes.push_back(i);
      factorTable[i] = (int)((1 - i + MOD) % MOD);
    }
    for (size_t j = 0; j < primes.size(); ++j) {
      int prime = primes[j];
      long long product = (long long)i * prime;
      if (product > limit) {
        break;
      }
      isComposite[product] = 1;
      if (i % prime == 0) {
        factorTable[product] = factorTable[i];
        break;
      }
      long long term = (1 - prime + MOD) % MOD;
      factorTable[product] = (int)((long long)factorTable[i] * term % MOD);
    }
  }
  long long running = 0;
  for (int i = 1; i <= limit; ++i) {
    running += (long long)i * factorTable[i] % MOD;
    if (running >= MOD) {
      running -= MOD;
    }
    prefixSum[i] = (int)running;
  }
}
```

- When `i` is prime, `factorTable[i]` stores `(1 - i) mod MOD`.
- When `prime` already divides `i`, the distinct prime set does not change, so `factorTable[product]` copies `factorTable[i]`.
- When `prime` is new to `i`, `factorTable[product]` multiplies by `(1 - prime) mod MOD`.
- The second loop multiplies each entry by `i` and accumulates `prefixSum[i]`.

Role: `prefixAt` evaluates `G(value)` using `prefixSum` for small arguments and memoized division blocking above `sieveLimit`.

```cpp
static int prefixAt(long long value, long long base, int* memo, unsigned char* seen) {
  if (value <= sieveLimit) {
    return prefixSum[value];
  }
  int key = (int)(base / value);
  if (seen[key]) {
    return memo[key];
  }
  long long total = triSum(value);
  long long prevSquare = 1;
  for (long long left = 2; left <= value; ) {
    long long quotient = value / left;
    long long right = value / quotient;
    long long curSquare = squareSum(right);
    long long band = curSquare - prevSquare;
    if (band < 0) {
      band += MOD;
    }
    total -= band * prefixAt(quotient, base, memo, seen) % MOD;
    if (total < 0) {
      total += MOD;
    }
    prevSquare = curSquare;
    left = right + 1;
  }
  seen[key] = 1;
  memo[key] = (int)total;
  return (int)total;
}
```

- `key = (int)(base / value)` uniquely indexes every quotient above `sieveLimit`.
- Each loop step covers all `d` in `left..right` sharing the same `quotient = value / left`.
- `prevSquare` carries the previous `squareSum`, so each iteration computes `squareSum(right)` once.
- `band` multiplies the recursive result `prefixAt(quotient, base, memo, seen)` and subtracts modulo `MOD`.

Role: the main harmonic loop accumulates the LCM sum over blocks where both quotients stay constant.

```cpp
  for (long long left = 1; left <= smaller; ) {
    long long qRows = smaller / left;
    long long qCols = larger / left;
    long long rRows = smaller / qRows;
    long long rCols = larger / qCols;
    long long right = rRows <= rCols ? rRows : rCols;
    long long curPrefix;
    if (rRows <= rCols) {
      curPrefix = prefixAt(right, smaller, &memoRows[0], &seenRows[0]);
    } else {
      curPrefix = prefixAt(right, larger, &memoCols[0], &seenCols[0]);
    }
    long long diff = curPrefix - prevPrefix;
    if (diff < 0) {
      diff += MOD;
    }
    long long weight = triSum(qRows) * triSum(qCols) % MOD;
    answer += diff * weight % MOD;
    if (answer >= MOD) {
      answer -= MOD;
    }
    prevPrefix = curPrefix;
    left = right + 1;
  }
```

- `right` stops at whichever quotient `qRows` or `qCols` drops first.
- Choosing `smaller` or `larger` as `base` guarantees `right` is a valid quotient of `base` for `prefixAt`.
- `prevPrefix` caches the previous endpoint so each block computes `diff` with one lookup.
- `weight` equals `triSum(qRows) * triSum(qCols) mod MOD` across the whole block.

## Complexity

Let `n = min(N, M)` and `B = min(n, 100000)`.

- Sieve time: `O(B)` arithmetic operations to fill `factorTable` and `prefixSum`.
- Recurrence time: `O(sum_{k=1..floor(n/B)} sqrt(n / k))`, which is `O(n^(3/4) / B^(1/2))` and gives `O(n^(2/3))` when `B = n^(2/3)`.
- Outer loop time: `O(sqrt(N) + sqrt(M))` blocks, each doing `O(1)` work after memo lookup.
- Space: `O(B)` bytes for `isComposite`, `factorTable`, and `prefixSum`, plus `O(max(N, M) / B)` entries for `memoRows` and `memoCols`.
- I/O: `O(1)` bytes read through `inputBuffer` and at most nine bytes written by `writeLong`.
