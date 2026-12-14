# FUNFACT - Fun with Factorials (SPOJ)

<https://www.spoj.com/problems/FUNFACT/>

## Problem

Given x, the largest number formable with x digits is 10^x - 1. Find the largest n such that n! does not exceed it.

| item | bound |
|---|---|
| cases t | about 10^5 |
| x | 1 to 10^9 |
| answer n | up to about 1.3 * 10^8 |

Sample:

```
2
1
7
```

Output:

```
3
10
```

## Idea

For n >= 5, n! is a multiple of 10, so `n! <= 10^x - 1` is the same as `n! < 10^x`, i.e. `floor(log10(n!)) < x`. For x <= 19 an exact 64-bit factorial table answers directly. Beyond that n > 20, and `log10(n!)` comes from the Stirling series, searched with binary search in long double. A candidate whose distance to x is under 1e-6 is re-decided with the same series evaluated in `__float128`.

## Why It Works

1. `10^x - 1` is exactly the largest x-digit value, and `n! < 10^x` excludes it only when `n! = 10^x`, impossible for n >= 2 since n! is not a power of 10.
2. `log10(n!)` is strictly increasing, so the set of n with `log10(n!) < x` is a prefix and binary search finds its last element.
3. At n >= 21 the omitted Stirling term is below 1e-17 of a decade, while long double rounding is about 1e-10 and consecutive values differ by at least `log10(21) > 1`, so the search is off by at most one.
4. The `__float128` re-check, with roughly 1e-25 absolute error, settles any case inside the 1e-6 guard band.
5. For x <= 19 the comparison is done in exact integer arithmetic.

| term | meaning |
|---|---|
| `x` | number of digits |
| `n` | factorial argument |

## Code

```cpp
  while (hi - lo > 1) {
    const long long mid = lo + (hi - lo) / 2;
    if (stirlingLog10(mid) < (ld)x) lo = mid;
    else hi = mid;
  }
```

```cpp
  lnFact += inv / 12.0L;
  lnFact -= inv * inv2 / 360.0L;
  lnFact += inv * inv2 * inv2 / 1260.0L;
  lnFact -= inv * inv2 * inv2 * inv2 / 1680.0L;
  lnFact += inv * inv2 * inv2 * inv2 * inv2 / 1188.0L;
```

```cpp
    if (quadLog10Factorial(lo) >= (quad)x) lo--;
    else if (quadLog10Factorial(lo + 1) < (quad)x) lo++;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log N) Stirling evaluations, N = 2 * 10^8 | O(1) |
| all cases | O(t log N) | O(1) |

| measure | Big O |
|---|---|
| time | t log N |
| space | O(1) |
