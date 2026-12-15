# FIBPOL - Fibonacci Polynomial (SPOJ)

<https://www.spoj.com/problems/FIBPOL/>

## Problem

For the Fibonacci polynomial A(x) = x F(1) + x^2 F(2) + ... = sum x^n F(n), decide for each given integer value A(x) = k whether x is rational.

| item | bound |
|---|---|
| cases T | up to 100000 |
| A(x) | 0 to 10^17 |

Sample:

```
5
0
1
2
3
4
```

Output:

```
1
0
1
0
0
```

## Idea

The series is geometric in disguise: A(x) = x / (1 - x - x^2). Setting A(x) = k gives k x^2 + (k+1) x - k = 0, so x is rational exactly when the discriminant 5k^2 + 2k + 1 is a perfect square. Since k reaches 10^17, the discriminant reaches 5·10^34 and needs 128-bit arithmetic; its integer square root is estimated in `long double` and then corrected with exact 128-bit comparisons.

## Why It Works

1. `x F(1) + x^2 F(2) + ...` equals `x / (1 - x - x^2)`, so A(x) = k is a quadratic equation in x.
2. For k = 0 the equation is x = 0, rational; for k > 0 it is `k x^2 + (k+1) x - k = 0` with rational coefficients.
3. A quadratic with rational coefficients has a rational root exactly when its discriminant is the square of a rational; here the discriminant is the integer 5k^2 + 2k + 1, so the test is "perfect integer square".
4. The square root estimate is only a starting point; the two correction loops compare 128-bit squares exactly, so rounding can never change the verdict.

| term | meaning |
|---|---|
| `k` | the given value A(x) |
| `discriminant` | 5k^2 + 2k + 1 |

## Code

```cpp
    U128 discriminant = 5 * k * k + 2 * k + 1;
    U64 root = isqrtU128(discriminant);
    std::printf("%d\n", (U128)root * root == discriminant ? 1 : 0);
```

```cpp
  long double approximate = std::sqrt((long double)value);
  U64 root = (U64)approximate;
  while ((U128)root * root > value) root--;
  while ((U128)(root + 1) * (root + 1) <= value) root++;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(T) |
| space | O(1) |
