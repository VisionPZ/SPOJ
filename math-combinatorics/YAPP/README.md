# YAPP - Yet Another Permutation Problem (SPOJ)

<https://www.spoj.com/problems/YAPP/>

## Problem

Count the permutations of `1..N` in which the maximum of every interval `[i..j]` is at index `i` or index `j`, modulo 1000000007.

| item | bound |
|---|---|
| cases T | up to 10000 |
| N | up to 1000000000 |

Sample:

```
1
2
```

Output:

```
2
```

## Idea

The interval `[1..N]` forces the maximum `N` to an end. Removing it leaves the same property on `1..N-1`, so `f(N) = 2 * f(N-1)` with `f(1) = 1`, hence `f(N) = 2^(N-1)`, evaluated by binary exponentiation modulo 1000000007.

## Why It Works

1. In `[1..N]` the maximum is `N`, so `N` must sit at position 1 or position N.
2. Every interval not touching that position lies inside the other `N-1` positions and must satisfy the property itself, and the reverse holds because any interval touching the end has `N` as its maximum at that end.
3. The two choices of end are disjoint and symmetric, giving `f(N) = 2 * f(N-1)` for `N >= 2`, with `f(1) = 1`.
4. Induction gives `f(N) = 2^(N-1)`; squaring `base` and multiplying into `answer` per set bit evaluates it in `O(log N)`.

| term | meaning |
|---|---|
| `f(N)` | valid permutations of `1..N` |
| `exponent` | `N - 1` |
| `modulus` | 1000000007 |

## Code

```cpp
    while (exponent > 0) {
      if ((exponent & 1) != 0) {
        answer = answer * base % modulus;
      }
      base = base * base % modulus;
      exponent >>= 1;
    }
```

```cpp
    if (std::scanf("%lld", &n) != 1) {
      return 1;
    }
```

```cpp
    std::printf("%lld\n", answer);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log N) | O(1) |

| measure | Big O |
|---|---|
| time | logarithmic in N per case |
| space | O(1) |
