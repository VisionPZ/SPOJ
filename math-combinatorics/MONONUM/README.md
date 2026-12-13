# MONONUM - Monotonous numbers (SPOJ)

<https://www.spoj.com/problems/MONONUM/>

## Problem

For each n, report the ratio of n-digit decreasing integers to n-digit increasing integers, with six fractional digits. A number is increasing when every digit is at most the digit to its right, decreasing when every digit is at least the digit to its right. Only positive n-digit integers without leading zeros are counted.

| item | bound |
|---|---|
| cases t | up to 10000 |
| n | 1 to 1000000 |
| output | six fractional digits |

Sample:

```
2
1
2
```

Output:

```
1.000000
1.200000
```

## Idea

An increasing n-digit number is a multiset of n digits from 1 to 9, giving `C(n+8,8)`. A decreasing n-digit number is a multiset of n digits from 0 to 9 minus the all-zero multiset, giving `C(n+9,9) - 1`. Since `C(n+9,9) = C(n+8,8) * (n+9) / 9`, the ratio is `(n+9)/9 - 1/C(n+8,8)`.

## Why It Works

1. Non-decreasing digits with a nonzero first digit use only digits 1 to 9, so stars and bars gives `C(n+8,8)`.
2. Non-increasing digits with a nonzero first digit are all multisets over 0 to 9 except the all-zero one, so `C(n+9,9) - 1`.
3. Dividing the two counts gives `(n+9)/9 - 1/C(n+8,8)`.
4. For n above 100 the correction `1/C(n+8,8)` is below `2.2e-6` micro-units, while a fractional part `k/9` stays at least `1/18` micro-unit away from a rounding boundary, so rounding `(n+9)/9` is exact.
5. For n at most 100 the scaled numerator and denominator fit in 128-bit integers, so round-half-up is exact.

## Code

```cpp
      unsigned __int128 count = increasing;
      unsigned __int128 decreasing =
          count * static_cast<unsigned __int128>(digits + 9) / 9 - 1;
      unsigned __int128 numerator = decreasing * 1000000;
      scaled = static_cast<unsigned long long>((2 * numerator + count) / (2 * count));
```

```cpp
      unsigned long long value =
          static_cast<unsigned long long>(digits + 9) * 1000000ULL;
      scaled = value / 9;
      if ((value % 9) * 2 >= 9) ++scaled;
```

```cpp
    std::printf("%llu.%06llu\n", scaled / 1000000, scaled % 1000000);
```

## Complexity

| phase | time | space |
|---|---|---|
| one test | O(1) | O(1) |
| whole input | O(t) | O(1) |

| measure | Big O |
|---|---|
| time | linear in t |
| space | O(1) |
