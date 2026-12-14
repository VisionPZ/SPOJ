# GCDEX2 - GCD Extreme (harder) (SPOJ)

<https://www.spoj.com/problems/GCDEX2/>

## Problem

For each query N, compute `G(N) = sum of gcd(i, j)` over all pairs `1 <= i < j <= N`, taken modulo 2^64.

| item | bound |
|---|---|
| cases T | up to 10000 |
| N | 1 to 235711131719 |
| judge limit | 1 s for N <= 10000, 20 s for the larger files |
| source limit | 10 KB |

Sample:

```
5
1
4
100
1000000
100000000000
```

Output:

```
0
7
13015
4071628673912
5482289417216306300
```

## Idea

Count pairs by their gcd: pairs with `gcd(i, j) = d` are exactly `d` times the coprime pairs below `floor(N/d)`, and those number `Phi(floor(N/d)) - 1` with `Phi(m) = sum of phi(k)` for `k <= m`. Hence

```
G(N) = sum over d of d * (Phi(floor(N/d)) - 1)
```

and `floor(N/d)` takes only `O(sqrt N)` distinct values, so G is a block sum once Phi is known. Phi itself is obtained by the Du Jiao identity `Phi(n) = n(n+1)/2 - sum over d >= 2 of Phi(floor(n/d))`, grouped into quotient blocks and memoized above a sieve of `10^7` totients. Everything is unsigned 64-bit arithmetic, which is exactly the required modulo 2^64.

| term | meaning |
|---|---|
| `totientPrefix` | Phi up to the sieve limit |
| `memo`, `ready` | Phi above the sieve limit, per query |
| `root` | `floor(sqrt(N))`, the memo index boundary |

## Why It Works

1. Each pair `i < j` has one gcd `d`, so grouping pairs by `gcd(i, j) = d` counts every pair once.
2. Dividing both coordinates by `d` gives a bijection with coprime pairs `i' < j' <= floor(N/d)`.
3. Coprime pairs below `m` are `sum of phi(j')` for `j' = 2..m`, which is `Phi(m) - 1`.
4. `floor(N/d)` is constant on blocks `[l, r]` with `r = N / floor(N/l)`, so each block is one multiplication.
5. `sum_{d=1}^{n} Phi(floor(n/d)) = n(n+1)/2` because `Phi(x) = sum_{e<=x} phi(e)` and each `e` appears `floor(n/e)` times, giving the Du Jiao recursion.
6. All operations are additions and multiplications on unsigned 64-bit integers, whose wraparound is exactly arithmetic mod 2^64.

## Code

```cpp
static U64 totientSum(U64 value) {
  if (value <= static_cast<U64>(sieveLimit)) return totientPrefix[static_cast<size_t>(value)];
  int index = slot(value);
  if (ready[static_cast<size_t>(index)]) return memo[static_cast<size_t>(index)];
  U64 result = triangular(value);
  for (U64 left = 2, right; left <= value; left = right + 1) {
    U64 quotient = value / left;
    right = value / quotient;
    result -= (right - left + 1) * totientSum(quotient);
  }
  ready[static_cast<size_t>(index)] = 1;
  memo[static_cast<size_t>(index)] = result;
  return result;
}
```

```cpp
  for (U64 left = 1, right; left <= n; left = right + 1) {
    U64 quotient = n / left;
    right = n / quotient;
    U64 count = right - left + 1;
    U64 boundaries = left + right;
    U64 indexSum;
    if (boundaries & 1ULL) indexSum = boundaries * (count / 2);
    else indexSum = (boundaries / 2) * count;
    answer += indexSum * (totientSum(quotient) - 1);
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve up to L | O(L log log L) | O(L) |
| Phi recursion | O(N / sqrt(L)) block steps | O(sqrt N) memo entries |
| one query | O(sqrt N) blocks plus the recursion | O(sqrt N) |

| measure | Big O |
|---|---|
| time per query | sublinear, about O(N / sqrt L) with L = 10^7 |
| space | O(L) for the sieve, 64-bit entries |
