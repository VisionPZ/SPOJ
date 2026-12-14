# IMMERSED (SPOJ)

<https://www.spoj.com/problems/IMMERSED/>

## Problem

Cell growth follows `P = N * N^(c*N)`, where `P` is the growth, `N` the elapsed days and `c` the toxicity level. For each test case `(P, c)` output the exact time `N` as a decimal with at least 6 places.

| item | bound |
|---|---|
| cases T | up to 40000 |
| growth P | 1 to 10^15 |
| toxicity c | 1 to 5 |

Sample:

```
3
1 1
3 4
100 1
```

Output:

```
1.000000
1.207384
3.086308
```

## Idea

Since `N * N^(c*N) = N^(1 + c*N)`, taking logarithms turns the equation into `(1 + c*N) * ln N = ln P`. The left side is strictly increasing and convex on `N >= 1`, so it has a single root, and Newton's method started above the root converges monotonically. Starting at `N = 100` is above every legal root (the largest, at `c = 1, P = 10^15`, is about 12.63), and 12 iterations reach long-double precision.

## Why It Works

1. `f(N) = (1 + c*N) * ln N - ln P` has derivative `c*ln N + (1 + c*N)/N > 0` for `N >= 1`, so the root is unique.
2. `f(1) = -ln P <= 0` and `f(100) > 0` for every legal `(P, c)`, so the root always lies in `[1, 100]`.
3. `f''(N) = (c*N - 1)/N^2 >= 0` on `[1, infinity)`: the function is convex, so a Newton step from a point above the root lands above the root again and decreases monotonically.
4. Quadratic convergence plus 12 fixed steps leaves only rounding error, far below the 10^-6 the judge requires.
5. `%.6Lf` prints exactly six decimal places.

| term | meaning |
|---|---|
| `days` | current approximation of N |
| `target` | ln P |
| `slope` | f'(N) |

## Code

```cpp
    const long double c = static_cast<long double>(toxicity);
    const long double target = std::logl(static_cast<long double>(growth));
```

```cpp
      const long double logDays = std::logl(days);
      const long double value = (1.0L + c * days) * logDays - target;
      const long double slope = c * logDays + (1.0L + c * days) / days;
      days -= value / slope;
```

```cpp
    std::printf("%.6Lf\n", days);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) (12 Newton steps) | O(1) |
| all cases | O(T) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of cases |
| space | O(1) |
