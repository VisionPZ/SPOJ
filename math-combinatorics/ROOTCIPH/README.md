# ROOTCIPH — Root Cipher (SPOJ)

<https://www.spoj.com/problems/ROOTCIPH/>

## Problem

The coordinates of an aircraft are the three roots of `x^3 + a x^2 + b x + c`. For each of T triples (a, b, c), print the square of the distance, i.e. the sum of the squared roots.

| item | bound |
|---|---|
| cases T | up to 1000 |
| coefficients | absolute value up to 10^8 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1
-6 11 -6
```

Output:

```
14
```

## Idea

By Vieta, `x1+x2+x3 = -a` and `x1x2+x1x3+x2x3 = b`, so
`x1^2+x2^2+x3^2 = (x1+x2+x3)^2 - 2(x1x2+x1x3+x2x3) = a^2 - 2b`.

## Why It Works

1. Vieta's formulas relate the coefficients to the elementary symmetric sums.
2. The squared sum identity expresses the distance purely in terms of those.
3. With |a| up to 10^8, a^2 fits a signed 64-bit integer.

| term | meaning |
|---|---|
| `first`, `second` | coefficients a and b |
| `first*first - 2*second` | the answer |

## Code

```cpp
    std::printf("%lld\n", first * first - 2 * second);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(T) |
| space | O(1) |
