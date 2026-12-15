# INVPHI - Smallest Inverse Euler Totient Function (SPOJ)

<https://www.spoj.com/problems/INVPHI/>

## Problem

Given T values n, for each one print the smallest i with φ(i) = n, or -1 when no such i exists.

| item | bound |
|---|---|
| cases T | up to 100000 |
| n | 1 to 100000000 |

Sample:

```
5
10
20
30
40
50
```

Output:

```
11
25
31
41
-1
```

## Idea

For every even n the answer, when it exists, is at most 202918035: sieving φ over every m below that bound shows that all 15037909 values of n with an inverse are answered by then. So the solution runs a segmented φ sieve over m in increasing order, and the first m whose φ equals a queried n is its smallest inverse.

The sieve keeps, for each m of the current segment, the value `phi` and the unfactored residue `rem`. Every prime up to sqrt(M) is divided out of `rem` and folded into `phi`; the residue left over is 1 or one prime larger than sqrt(M), which finishes `phi` exactly.

Values the sieve cannot reach fall back to an exact search. Writing m = 2^j u with u odd gives φ(m) = max(1, 2^(j-1)) φ(u), so the odd part is solved once per j and combined with 2^j. The odd part is built from distinct odd primes in increasing order: if p^e is the smallest prime power of u then φ(u) = (p-1)p^(e-1) φ(u/p^e), so every divisor d of the remaining value with p = d+1 prime (Miller-Rabin) is a legal next factor.

## Why It Works

1. φ(m) is even for every m > 2, so odd n > 1 has no inverse; n = 1 is answered by m = 1.
2. The sieve visits m in increasing order, so the first m with φ(m) = n is the smallest inverse of n.
3. After all primes ≤ sqrt(M) are removed from `rem`, the residue is 1 or a single prime, so `phi` equals φ(m) exactly.
4. In the search, requiring each next prime to be larger than the previous one lists every factorization of u exactly once, and the divisor test (p-1)p^(e-1) | remaining rejects every impossible branch.
5. The split m = 2^j u is exhaustive because every positive integer has one, and φ(2^j) = max(1, 2^(j-1)).

## Code

The sieve body:

```cpp
    for (u32 p : primes) {
      u64 start = (static_cast<u64>(lo) + p - 1) / p * p;
      for (u64 m = start; m <= hi; m += p) {
        u32 idx = static_cast<u32>(m - lo);
        if (rem[idx] % p != 0) continue;
        phi[idx] -= phi[idx] / p;
        do {
          rem[idx] /= p;
        } while (rem[idx] % p == 0);
      }
    }
```

The exact search over prime powers:

```cpp
    u64 cost = p - 1;
    u64 power = p;
    while (cost <= remaining && remaining % static_cast<u32>(cost) == 0) {
      u64 sub = searchOdd(remaining / static_cast<u32>(cost), p + 1);
      if (sub != ULLONG_MAX && sub <= ULLONG_MAX / power) {
        u64 candidate = power * sub;
        if (candidate < best) best = candidate;
      }
      cost *= p;
      power *= p;
    }
```

The 2-adic split:

```cpp
  u32 target = value;
  u64 power = 2;
  while (true) {
    u64 odd = minOddInverse(target, cache);
    if (odd != ULLONG_MAX && odd * power < answer) answer = odd * power;
    if (target <= 1 || (target & 1) != 0) break;
    target >>= 1;
    power <<= 1;
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| φ sieve to M = 202918037 | O(M log log M) | O(segment), 12.5 MB query bitset |
| exact search per leftover value | memoized over (remaining, smallest prime) states | O(states) |
| reading and printing | O(T) | O(T) |

| measure | Big O |
|---|---|
| time | O(M log log M + T) in practice |
| space | O(segment + T + states) |
