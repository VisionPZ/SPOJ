# POLCONST - Constructible polygons (SPOJ)

<https://www.spoj.com/problems/POLCONST/>

## Problem

For each of T side counts n, decide whether the regular n-gon can be constructed with compass and straight-edge, and print `Yes` or `No`.

| item | bound |
|---|---|
| cases T | below 50000 |
| sides n | 3 to 1000000 |

Sample:

```
5
5
6
7
8
9
```

Output:

```
Yes
Yes
No
Yes
No
```

## Idea

The Gauss-Wantzel theorem: a regular n-gon is constructible exactly when `n = 2^k * p1 * ... * pm`, where the `pi` are distinct Fermat primes of the form `2^(2^j) + 1`. Below `10^6` the only Fermat primes are 3, 5, 17, 257 and 65537, so dividing out every factor 2 and then each of those primes at most once decides the case: constructible iff nothing but 1 remains.

## Why It Works

1. Gauss proved that an odd prime can divide a constructible polygon's side count only once and must be a Fermat prime.
2. Powers of 2 always stay constructible, since bisecting an angle is a compass and straight-edge step.
3. Every `pi - 1` is a power of 2, so after removing all 2s the residual is 1 exactly for `n = 2^k * p1 * ... * pm`.
4. The next Fermat number `2^32 + 1` already exceeds `10^6`, so the five listed primes are complete for the given bound.

| term | meaning |
|---|---|
| `sides` | the side count n |
| `fermat` | the Fermat primes 3, 5, 17, 257, 65537 |

## Code

```cpp
    while (sides > 0 && sides % 2 == 0) sides /= 2;
    for (int prime : fermat) {
      if (sides % prime == 0) sides /= prime;
    }
```

```cpp
    std::printf("%s\n", sides == 1 ? "Yes" : "No");
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log n) | O(1) |
| all cases | O(T log n) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the test cases times the side-count bits |
| space | O(1) |
