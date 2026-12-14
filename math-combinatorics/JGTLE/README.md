# JGTLE - Jalil Got TLE (SPOJ)

<https://www.spoj.com/problems/JGTLE/>

## Problem

The statement hands you a cubic reference program: for each test case with positive integers a, b and c it adds j*k for every 1 <= i <= a, 1 <= j <= b, 1 <= k <= c, then prints `Case t: result`. Reproduce its output without the triple loop.

| item | bound |
|---|---|
| cases T | up to 1000 |
| a | up to 30 |
| b | up to 100000 |
| c | up to 10000 |

Sample:

```
3
1 4 3
3 4 2
143 342 777
```

Output:

```
Case 1: 60
Case 2: 90
Case 3: 2535110464887
```

## Idea

The term j*k does not depend on i, so the i-loop only multiplies by a, and the remaining double sum factors into two triangular numbers:

```cpp
    long long sumB = static_cast<long long>(b) * (b + 1) / 2;
    long long sumC = static_cast<long long>(c) * (c + 1) / 2;
```

## Why It Works

1. For fixed j and k the innermost loop adds j*k exactly a times, so the i-loop contributes a*j*k.
2. Summing j*k over all pairs separates as (1+...+b) * (1+...+c), and 1+...+n is n*(n+1)/2.
3. The largest legal value is 30 * 5000050000 * 50005000 = 7500825007500000000, which is below 2^63-1, so signed 64-bit arithmetic is exact.
4. b is widened before multiplying by b+1, so the intermediate 100000*100001 never wraps a 32-bit int.

| term | meaning |
|---|---|
| `sumB` | 1 + 2 + ... + b |
| `sumC` | 1 + 2 + ... + c |

## Code

```cpp
    long long result = static_cast<long long>(a) * sumB * sumC;
    std::printf("Case %d: %lld\n", tc, result);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |
| whole input | O(T) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of cases |
| space | O(1) |
