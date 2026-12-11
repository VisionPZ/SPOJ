# IITKWPCB - Largest Coprime Below Half (SPOJ)

<https://www.spoj.com/problems/IITKWPCB/>

## Problem

For each N up to 10^12, print the largest non-negative integer at most floor(N/2) that is coprime to N.

| item | bound |
|---|---|
| cases T | up to 1000 |
| N | 1 to 10^12 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
4
3
4
5
100
```

Output:

```
1
1
2
49
```

## Idea

Start at `N/2` and walk down until `gcd(candidate, N) = 1`.

## Why It Works

1. Coprimality is checked exactly by Euclid's gcd.
2. The first candidate that passes is the largest one below the bound.
3. The density of numbers coprime to N is `phi(N)/N`, which for N below 10^12 never forces a long walk: even the most composite N has only a few small prime factors, so a handful of steps suffice.

| term | meaning |
|---|---|
| `candidate` | current value tested |
| `value` | N |

## Code

```cpp
    long long candidate = value / 2;
    while (std::gcd(candidate, value) != 1) candidate--;
    std::printf("%lld\n", candidate);
```

## Complexity

| phase | time | space |
|---|---|---|
| one value | O(gap log N) | O(1) |

| measure | Big O |
|---|---|
| time | O(T log N) in practice |
| space | O(1) |
