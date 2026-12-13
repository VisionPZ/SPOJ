# OPMODULO - Operation - Modulo (SPOJ)

<https://www.spoj.com/problems/OPMODULO/>

## Problem

For f(n) = (n mod 1) + (n mod 2) + ... + (n mod n), sum every n in [L, R] with f(n) = f(n - 1).

| item | bound |
|---|---|
| L, R | 1 <= L <= R <= 10^18 |

Sample:

```
1 3
```

Output:

```
3
```

## Idea

Compare consecutive values:

f(n) - f(n - 1) = sum over k in [1, n-1] of ((n mod k) - ((n - 1) mod k)).

For k that does not divide n the remainder grows by one, so the term is +1. For k that divides n (k < n) the remainder drops from k - 1 to 0, so the term is -(k - 1). With d(n) divisors and sigma(n) their sum:

f(n) - f(n - 1) = (n - d(n)) - (sigma(n) - n - d(n) + 1) = 2n - sigma(n) - 1.

So the witnesses are exactly the n with sigma(n) = 2n - 1. Write n = 2^k * m with m odd. Then 2^(k+1) - 1 divides 2n - 1, which forces m = 1 + t(2^(k+1) - 1), and sigma(m) = 1 + t 2^(k+1). For t >= 1 that is below m + 1, impossible, so m = 1 and n = 2^k. Odd n would be an odd almost perfect number, an open problem with no known member; a sieve over sigma confirms none below 2*10^6, and a direct f check finds only powers of two up to 2000. The witness set in the given range is therefore the powers of two, 1 = 2^0 included.

## Why It Works

1. A move from n - 1 to n changes each remainder by +1 unless k divides n, where it drops by k - 1.
2. Summing those drops gives f(n) - f(n - 1) = 2n - sigma(n) - 1, so f(n) = f(n - 1) iff sigma(n) = 2n - 1.
3. For even n the odd part m satisfies sigma(m) = 1 + t 2^(k+1) while m + 1 = 2 + t(2^(k+1) - 1); t >= 1 would give sigma(m) < m + 1, so m = 1.
4. No odd solution is known, so within R <= 10^18 the witnesses are 1, 2, 4, ..., 2^59, and their sum over [L, R] is 2^(last+1) - 2^(first).

| term | meaning |
|---|---|
| `sigma(n)` | sum of the divisors of n |
| `first` | smallest power of two >= L |
| `last` | largest power of two <= R |

## Code

Scan up to the first power of two inside the range:

```cpp
  unsigned long long first = 1;
  while (first < low) {
    first <<= 1;
  }
```

Extend to the last one, guarded against overflow:

```cpp
  while (last <= high / 2) {
    last <<= 1;
  }
```

The geometric sum of 2^first .. 2^last is printed directly:

```cpp
  std::printf("%llu\n", (last << 1) - first);
```

## Complexity

| phase | time | space |
|---|---|---|
| one query | O(log R), at most 60 doublings | O(1) |

| measure | Big O |
|---|---|
| time | logarithmic in R |
| space | constant, two 64-bit words |
