# ABSURD - Absurd prices (SPOJ)

<https://www.spoj.com/problems/ABSURD/>

## Problem

A positive integer has absurdity `2a` when, after removing trailing zeros, it has `a` digits and last digit other than 5, and `2a - 1` when that last digit is 5. A price `c` in cents is absurd when the closed interval `[0.95c, 1.05c]` contains an integer whose absurdity is smaller than the absurdity of `c`. For each of `t` prices up to `10^9`, decide whether it is absurd.

| item | bound |
|---|---|
| cases t | no explicit bound in the statement |
| price c | 1 to 1000000000 |

Sample:

```
4
99
49998
90000
970000000
```

Output:

```
absurd
absurd
not absurd
absurd
```

## Idea

The interval is `[ceil(19c/20), floor(21c/20)]`, computed exactly in integers. Every integer `e` in it is `x * 10^z` with `x` not divisible by 10, and the absurdity of `e` is fixed by the digit count `a` of `x` and whether `x` ends in 5. For each `z` from 0 to 10 the valid `x` form the range `[ceil(low/10^z), floor(high/10^z)]`. Inside a range, the smallest digit count wins, and within one digit count a value ending in 5 is better by one. The minimum over all `z` is compared with the absurdity of `c` itself.

## Why It Works

1. Stripping zeros from `e` is unique: `e = x * 10^z` with `x` ending in a non-zero digit, so `absurdity(e)` is a function of `x` alone.
2. For a fixed `z`, `x * 10^z` lies in `[low, high]` exactly when `x` lies in `[ceil(low/10^z), floor(high/10^z)]`.
3. Absurdity grows with the digit count `a`, and `2a - 1 < 2a`, so a range is best represented by its shortest numbers, taking one ending in 5 when available.
4. Ranges with `x` divisible by 10 only overestimate the absurdity of the corresponding `e`, and that `e` is reconsidered exactly at its true number of trailing zeros, so the minimum is exact.

| term | meaning |
|---|---|
| `low`, `high` | integer interval `[0.95c, 1.05c]` |
| `scale` | power of ten `10^z` |
| `digits` | digit count of the stripped value |

## Code

```cpp
static int absurdity(long long value) {
  while (value % 10 == 0) {
    value /= 10;
  }
  int digits = 0;
  for (long long rest = value; rest > 0; rest /= 10) {
    digits++;
  }
  return 2 * digits - (value % 10 == 5 ? 1 : 0);
}
```

```cpp
    long long low = (19 * price + 19) / 20;
    long long high = 21 * price / 20;
    int best = minimalAbsurdity(low, high);
    std::printf("%s\n", best < absurdity(price) ? "absurd" : "not absurd");
```

## Complexity

| phase | time | space |
|---|---|---|
| one price | O(digits^2) | O(1) |
| whole input | O(total digits) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1) |
