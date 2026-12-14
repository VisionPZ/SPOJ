# INTEGMAX - Maximum integral (SPOJ)

<https://www.spoj.com/problems/INTEGMAX/>

## Problem

Points with distinct x coordinates define a polygonal line when connected in x order. The integral is the area below the line and above the x axis. Given the N x values in increasing order and N y values in arbitrary order, pair them into points so the integral is maximal, and print it with one decimal digit. Test cases follow each other until a line with `-1`.

| item | bound |
|---|---|
| N | 2 to 10000 |
| x values | 1 to 10000, distinct and increasing |
| y values | 1 to 10000 |
| test cases | until `-1` |

Sample:

```
2
1 2
1 2
4
2 3 5 6
1 2 1 2
-1
```

Output:

```
1.5
7.0
```

## Idea

The area is the trapezoid sum `1/2 * sum((x[i+1] - x[i]) * (y[i] + y[i+1]))`. Each sorted x position i therefore has a fixed weight: `x[1] - x[0]` at the two ends and `x[i+1] - x[i-1]` inside. The task becomes maximizing `sum(w[i] * y[perm(i)])`, which the rearrangement inequality solves by sorting the weights and the y values and pairing them in the same order.

## Why It Works

1. Expanding the trapezoid sum shows the integral is linear in y: position i is multiplied by `w[i] / 2` with `w[i]` as above.
2. For weights `a <= b` and values `c <= d`, the sorted pairing wins: `ac + bd - ad - bc = (b - a)(d - c) >= 0`.
3. Every crossing pair can be swapped for a non-smaller sum, so repeated exchanges lead to sorted-with-sorted, which is therefore optimal.
4. Twice the integral is an integer sum, so printing `S / 2` with digit `0` or `5` is exact.

| term | meaning |
|---|---|
| `weight` | twice the coefficient of one y value |
| `twice` | twice the maximum integral |

## Code

```cpp
    for (int i = 0; i < n; i++) {
      long long low = x[i > 0 ? i - 1 : i];
      long long high = x[i + 1 < n ? i + 1 : i];
      weight[i] = high - low;
    }
```

```cpp
    std::sort(weight.begin(), weight.end());
    std::sort(y.begin(), y.end());
    long long twice = 0;
    for (int i = 0; i < n; i++) {
      twice += weight[i] * y[i];
    }
    std::printf("%lld.%d\n", twice / 2, twice % 2 == 0 ? 0 : 5);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N log N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N log N) per test case |
| space | O(N) |
