# CDRSANJ - Coder Sanjay (SPOJ)

<https://www.spoj.com/problems/CDRSANJ/>

## Problem

`F` is defined by `F(0) = 0`, `F(1) = 1`, `F(2) = 2`, `F(x) = 0` when `x` is an odd prime, and `F(a*b) = F(a) + F(b)` for the factor pair `a*b = x` whose sum `a+b` is minimum. One integer `x` is given; output `F(x)`.

| item | bound |
|---|---|
| x | 1 to 100000 |

Sample: `4` -> `4`.

## Idea

Write `x = 2^k * m` with `m` odd. Odd primes have `F = 0`, and every odd factor greater than 1 contributes 0, so the value is `2k` for even `x`, `0` for odd `x > 1`, and `1` for `x = 1`.

## Why It Works

1. For odd `x > 1`: a prime has `F = 0` by definition; a composite has a minimum-sum pair of two odd factors greater than 1, each already 0 by induction.
2. For even `x > 2`: the pair `(1, x)` is never minimal because `(2, x/2)` sums to `x/2 + 2 <= x + 1`. An odd factor greater than 1 contributes 0 and each factor 2 contributes 2, so `F(x) = 2 * v2(x)`.
3. The minimum-sum pair is unique, since `a+b` and `a*b` fix `a` and `b` as the roots of one quadratic, so the recursion is well defined.
4. `F(1) = 1` and `F(2) = 2` are the remaining base cases.

## Code

```cpp
    if (x % 2 != 0) {
        std::printf("0\n");
        return 0;
    }
```

```cpp
    int exponent = 0;
    while (x % 2 == 0) {
        x /= 2;
        ++exponent;
    }
    std::printf("%d\n", 2 * exponent);
```

## Complexity

| phase | time | space |
|---|---|---|
| one input | O(log x) | O(1) |
