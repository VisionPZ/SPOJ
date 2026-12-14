# SINEGGS - Sinha and eggs (SPOJ)

<https://www.spoj.com/problems/SINEGGS/>

## Problem

For each of T numbers N, decide whether N has an odd number of divisors, printing `YES` or `NO`.

| item | bound |
|---|---|
| cases T | up to 100000 |
| N | 1 to 10^11 |

Sample:

```
3
10
4
6
```

Output:

```
NO
YES
NO
```

## Idea

Divisors pair up as `d` and `N/d`, so the divisor count is odd exactly when one divisor is its own partner, that is when `N = d*d`. The answer is therefore `YES` iff N is a perfect square, computed as an integer square root.

## Why It Works

1. Every divisor `d < sqrt(N)` pairs with the distinct divisor `N/d`.
2. The only unpaired divisor is `sqrt(N)` itself, and it exists only when N is a perfect square.
3. Hence the number of divisors is odd iff N is a square.
4. `sqrt` from `<cmath>` is only a starting guess; the two correction loops move it to the exact integer root, so rounding can never change the verdict.

| term | meaning |
|---|---|
| `root` | exact integer square root of `value` |
| `value` | one test case N |

## Code

```cpp
        long long root = static_cast<long long>(std::sqrt(static_cast<long double>(value)));
        while ((root + 1) * (root + 1) <= value) {
            ++root;
        }
        while (root * root > value) {
            --root;
        }
```

```cpp
        std::printf("%s\n", root * root == value ? "YES" : "NO");
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |
| whole input | O(T) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of test cases |
| space | O(1) |
