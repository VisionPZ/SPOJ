# CEQU - Equation (SPOJ)

<https://www.spoj.com/problems/CEQU/>

## Problem

Given three positive integers `a`, `b` and `c`, decide whether `a*x + b*y = c` has at least one integer solution `(x, y)`, where `x` and `y` may be negative. Print `Case i: Yes` or `Case i: No`.

Input: `T` cases, each with `a b c`.

| item | bound |
|---|---|
| cases `T` | 1 to 100000 |
| `a`, `b`, `c` | 1 to 1000000 |
| time limit | 3 s |
| memory limit | 1536 MB |

Sample:

```
2
2 4 8
3 6 7
```

Output:

```
Case 1: Yes
Case 2: No
```

## Idea

The left side `a*x + b*y` can only produce multiples of the greatest common divisor of `a` and `b`. So a solution exists exactly when `gcd(a, b)` divides `c`.

That is Bezout's identity, one gcd per case, O(log min(a, b)). Checking every `(x, y)` pair would be unbounded.

## Why It Works

1. Every value `a*x + b*y` is a multiple of `g = gcd(a, b)`, so `g` must divide `c`.
2. Bezout's identity says some integers `(x0, y0)` satisfy `a*x0 + b*y0 = g`.
3. If `g` divides `c`, multiply that pair by `c/g` to get a solution.
4. Therefore divisibility is both necessary and sufficient.

| term | meaning |
|---|---|
| `first`, `second` | `a` and `b` |
| `target` | `c` |
| `gcd(first, second)` | largest integer dividing both |

Example: `a = 2, b = 4, c = 8` gives `gcd = 2`, and `2` divides `8`, so `Case 1: Yes`. For `a = 3, b = 6, c = 7` the gcd `3` does not divide `7`, so `Case 2: No`.

## Code

Euclid's algorithm, iteratively:

```cpp
int gcd(int first, int second) {
  while (second != 0) {
    int remainder = first % second;
    first = second;
    second = remainder;
  }
  return first;
}
```

The whole decision for one case:

```cpp
    fastio::writeText(target % gcd(first, second) == 0 ? ": Yes\n" : ": No\n");
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log min(a, b)) | O(1) |
| all cases | O(T log M) | O(1) |

Big O: time O(T log M) with M the largest value, space O(1).
