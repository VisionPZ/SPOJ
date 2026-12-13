# SUMPRO - Sum of Product (SPOJ)

<https://www.spoj.com/problems/SUMPRO/>

## Problem

For each N, compute the sum of x × y over all pairs with N / x = y (integer division), that is Σ x·⌊N/x⌋ for x from 1 to N, modulo 1000000007.

| item | bound |
|---|---|
| cases T | up to 500 |
| N | 1 to 10^9 |
| judge limit | 1 s, 1536 MB |
| source limit | 50000 B |

Sample:

```
3
2
4
6
```

Output:

```
4
15
33
```

## Idea

The quotient ⌊N/x⌋ changes value only O(√N) times, so the sum is grouped by runs of equal quotient instead of walking all N terms. Split at s = ⌊√N⌋: below s each term is added directly, above s every quotient q appears in one contiguous block and the tail collapses into a sum of triangular numbers. One case costs O(√N) instead of O(N).

## Why It Works

1. For x ≤ s, add x·⌊N/x⌋ term by term.
2. For x > s, q = ⌊N/x⌋ is at most Q = ⌊N/(s+1)⌋, and q holds exactly for x in (⌊N/(q+1)⌋, ⌊N/q⌋].
3. Summing those blocks telescopes: Σ q·(T(u_q) − T(u_{q+1})) = Σ T(u_q) − Q·T(s), with u_q = ⌊N/q⌋ and T(m) = m(m+1)/2.
4. u_{Q+1} = ⌊N/(Q+1)⌋ = s, so the last block ends exactly at the split point.

| term | meaning |
|---|---|
| `root` | s = ⌊√N⌋ |
| `lowerSum` | the x ≤ s part |
| `quotientCount` | Q = ⌊N/(s+1)⌋ |
| `upperSum` | Σ T(⌊N/q⌋) for q ≤ Q |
| `tailSum` | the x > s part, `upperSum` minus Q·T(s) |

Every partial sum is reduced modulo 1000000007, and all exact intermediates fit in 64 bits because N ≤ 10^9.

## Code

Split point, with the integer square root corrected to be exact:

```cpp
    long long root = static_cast<long long>(std::sqrt(static_cast<double>(number)));
    while ((root + 1) * (root + 1) <= number) root++;
    while (root * root > number) root--;
```

The lower half is a plain walk of at most √N terms:

```cpp
    for (long long x = 1; x <= root; x++) lowerSum += x * (number / x);
    lowerSum %= modulus;
```

The upper half adds one triangular number per quotient:

```cpp
    for (long long quotient = 1; quotient <= quotientCount; quotient++) {
      long long value = number / quotient;
      upperSum += value * (value + 1) / 2 % modulus;
    }
```

The tail subtracts the shared midpoint block, then the two halves are printed:

```cpp
    long long tailSum = (upperSum - (quotientCount % modulus) * midTriangle % modulus
                         + modulus) % modulus;
    std::printf("%lld\n", (lowerSum + tailSum) % modulus);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(√N) | O(1) |
| all cases | O(T·√N) | O(1) |

| measure | Big O |
|---|---|
| time | O(T·√N) |
| space | O(1) |

The naive sum over all x is O(N) per case, about 10^9 steps for the largest N; the grouped form needs about 2·√N ≈ 63000.
