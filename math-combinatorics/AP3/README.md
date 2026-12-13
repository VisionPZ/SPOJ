# AP3 - AP - Complete The Series (Hard) (SPOJ)

<https://www.spoj.com/problems/AP3/>

## Problem

An arithmetic progression of positive integers has at least 7 terms. Given its 3rd term, its 4th last term and its sum, print the number of terms and then the whole series.

| item | bound |
|---|---|
| test cases | at most 100 |
| values | fit in 64 bits |
| terms | positive integers |

Sample:

```
1
3 7 55
```

Output:

```
10
1 2 3 4 5 6 7 8 9 10
```

## Idea

Let the series be `a, a+d, ..., a+(n-1)d` with n terms and set `x = a + 2d` (3rd term) and `y = a + (n-4)d` (4th last term). Then `y - x = (n-6)d` and the sum is `S = n(2a + (n-1)d)/2 = n(x + y + d)/2`. Eliminating `d` gives the quadratic in n:

```
(x+y)n^2 - (7x+5y+2S)n + 12S = 0
```

Its discriminant is `D = (7x+5y+2S)^2 - 48(x+y)S`. Both inputs and the discriminant can be 64-bit values, so the square `D` needs up to 136 bits: the solution carries a small 192-bit unsigned type for that one product. The integer square root is found by binary search over 192-bit squares, then each root `n = (P ± sqrt(D)) / (2(x+y))` is validated exactly: `n >= 7`, `(y-x)` divisible by `n-6`, first term and last term both positive.

## Why It Works

1. The 3rd term and the 4th last term are `x = a+2d` and `y = a+(n-4)d`, so their difference is exactly `(n-6)d`.
2. The progression sum equals n times its average term, and the average is `(x + y + d)/2`.
3. Substituting `d = (y-x)/(n-6)` into the sum equation yields the quadratic, so every legal answer is one of its two roots.
4. A root is accepted only after dividing out the exact length, difference and first term, and checking both ends stay positive.
5. The larger valid root is printed first, matching the series that generated the data.

| term | meaning |
|---|---|
| `x`, `y` | 3rd term and 4th last term |
| `S` | total of the series |
| `n` | number of terms |
| `d` | common difference |

## Code

**Building the discriminant.** `P` and `48(x+y)S` are formed in 128 bits, then the 192-bit square and subtraction are exact.

```cpp
    u128 aSum = bigX + bigY;
    u128 p = 7 * bigX + 5 * bigY + 2 * bigS;
    U192 square = multiply(p, p);
    U192 cross = multiply(aSum * 48, bigS);
    U192 discriminant = subtract(square, cross);
```

**Roots and exact validation.** The square root is an integer binary search, and each candidate is checked against the original quantities.

```cpp
    u128 root = integer_sqrt(discriminant, p);
    u128 denominator = 2 * aSum;
    u128 best = 0;
    u128 numerators[2] = {p + root, p - root};
```

```cpp
  i128 difference = diff / span;
  i128 first = static_cast<i128>(x) - 2 * difference;
  i128 last = static_cast<i128>(y) + 3 * difference;
  return first >= 1 && last >= 1;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n + 68) | O(n) output |
| all cases | O(total printed terms) | O(total output) |

| measure | Big O |
|---|---|
| time | linear in the output size |
| space | linear in the output size |
