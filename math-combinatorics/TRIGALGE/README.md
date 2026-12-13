# TRIGALGE - Trigonometric Algebra (SPOJ)

<https://www.spoj.com/problems/TRIGALGE/>

## Problem

Given A, B and C, find x such that `A*x + B*sin(x) = C`, with `A >= B > 0`.

| item | bound |
|---|---|
| cases T | an integer below 100000 |
| A, B, C | integers below 100000, A >= B > 0 |
| output | x rounded to 6 decimals, one line per case |

Sample:

```
1
1 1 20
```

Output:

```
19.441787
```

## Idea

`f(x) = A*x + B*sin(x)` has derivative `A + B*cos(x) >= A - B >= 0`, and it is strictly increasing because equality would need `A == B` and `cos(x) == -1` at isolated points only. The root of `f(x) = C` is therefore unique, and it lies in `[(C-B)/A, (C+B)/A]`, inside `[-100000, 100000]`. Bisect that bracket 60 times, which shrinks a 200004-wide interval below `2e-13`, then print the midpoint with `%.6f`.

## Why It Works

1. `f` is continuous and strictly increasing, so it crosses `C` exactly once and bisection cannot converge to a wrong root.
2. After k halvings the bracket is `200004 / 2^k` wide; 60 steps leave `1.7e-13`, far below the `5e-7` needed to round 6 decimals correctly.
3. `A`, `B`, `C` are read as `double`, so all arithmetic is exact enough: the only approximation is `sin`, whose error is a few ulps.
4. A root that rounds to zero is normalized to `+0.0`, so a case with `C = 0` prints `0.000000`, never `-0.000000`.
5. Every `scanf` return value is checked, so malformed input ends the program instead of looping on stale values.

| term | meaning |
|---|---|
| `low`, `high` | current root bracket |
| `mid` | bracket midpoint, evaluated as `A*mid + B*sin(mid)` |

## Code

```cpp
    if (std::scanf("%lf %lf %lf", &a, &b, &c) != 3) return 0;
```

```cpp
      if (a * mid + b * std::sin(mid) < c) {
        low = mid;
      } else {
        high = mid;
      }
```

```cpp
    if (std::fabs(x) < 5e-7) x = 0.0;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(60) | O(1) |
| whole input | O(T) | O(1) |
