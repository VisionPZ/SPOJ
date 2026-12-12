# FACTCG2 - Prime Factorisation (SPOJ)

<https://www.spoj.com/problems/FACTCG2/>

## Problem

For each number `N` on its own input line, print `N` as a product of primes separated by ` x `, always starting with `1`.

Example: `8` becomes `1 x 2 x 2 x 2`, and `1` stays `1`.

| item | bound |
|---|---|
| `N` | 1 to 10000000 |
| lines | several, until end of file |
| time limit | 1 s |
| memory limit | 1536 MB |

Sample:

```
1
2
4
8
```

Output:

```
1
1 x 2
1 x 2 x 2
1 x 2 x 2 x 2
```

## Idea

Peel the number with its smallest prime factor again and again: 8 gives 2, then 4 gives 2, then 2 gives 2, then 1 stops. A sieve stores the smallest prime factor of every value once, so each peel is one array lookup.

That is O(log N) per number after an O(M log log M) sieve, with M = 10^7. Trial division by every candidate would be much slower.

## Why It Works

1. The sieve marks each composite with its smallest prime divisor, so a value's factor is never missed.
2. Dividing by that factor keeps the remaining part an integer, and the process ends at 1.
3. Factors come out in non-decreasing order, which is exactly the required format.
4. A prime is marked with itself, so it prints as one factor.

| term | meaning |
|---|---|
| `smallestPrimeFactor[v]` | smallest prime dividing `v` |
| `remaining` | the part of the number not yet printed |

Example: `12` peels `2`, `2`, `3`: `1 x 2 x 2 x 3`.

## Code

The sieve, one pass per prime over its multiples:

```cpp
  for (int value = 2; value <= maximumValue; value++) {
    if (smallestPrimeFactor[value] != 0) continue;
    for (int multiple = value; multiple <= maximumValue; multiple += value) {
      if (smallestPrimeFactor[multiple] == 0) smallestPrimeFactor[multiple] = value;
    }
  }
```

The peel loop that prints the factors:

```cpp
    for (int remaining = value; remaining > 1; remaining /= smallestPrimeFactor[remaining]) {
      fastio::writeText(" x ");
      fastio::writeInt(smallestPrimeFactor[remaining]);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | O(M log log M) | O(M) |
| one number | O(log N) | O(1) |

Big O: time O(M log log M + total factors), space O(M), with M = 10^7.
