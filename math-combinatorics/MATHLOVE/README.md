# MATHLOVE - Math Love (SPOJ)

<https://www.spoj.com/problems/MATHLOVE/>

## Problem

For each Y, decide whether some n satisfies Y = 0 + 1 + ... + n = n(n+1)/2 and print that n, otherwise print `NAI`.

| item | bound |
|---|---|
| cases T | 1 to 100000 |
| Y | 1 to 3000000000 |

Sample:

```
5
11
15
21
1
7626
```

Output:

```
NAI
5
6
1
123
```

## Idea

Y is triangular exactly when 1+8Y is an odd perfect square. Binary search the integer square root r of 1+8Y, then n = (r-1)/2, and confirm n(n+1)/2 = Y before printing n.

## Why It Works

1. n(n+1)/2 = Y is equivalent to (2n+1)^2 = 1+8Y, so a valid n exists exactly when 1+8Y is the square of an odd number.
2. The integer square root is found by binary search on `mid * mid <= disc`, so no floating-point rounding can misjudge a boundary.
3. r odd gives an integer n = (r-1)/2; the final multiplication check rejects every false positive.
4. 1+8Y is at most 24000000001, far inside 64-bit range, and T is linear in the input.

| term | meaning |
|---|---|
| `disc` | 1+8Y |
| `low` | floor of the square root of `disc` |

## Code

```cpp
    long long bound = 1;
    while (bound * bound <= disc) bound *= 2;
    long long low = 0;
    long long high = bound;
    while (low < high) {
      long long mid = low + (high - low + 1) / 2;
      if (mid * mid <= disc) {
        low = mid;
      } else {
        high = mid - 1;
      }
    }
```

```cpp
    if (low * low == disc && low % 2 == 1) {
      long long n = (low - 1) / 2;
      if (n * (n + 1) / 2 == y) {
        std::printf("%lld\n", n);
        continue;
      }
    }
    std::printf("NAI\n");
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log Y) | O(1) |
| all T cases | O(T log Y) | O(1) |
