# RAONE - Ra-One Numbers (SPOJ)

<https://www.spoj.com/problems/RAONE/>

## Problem

For each range [from, to] with both ends between 0 and 10^8, count the numbers whose even-position digit sum minus odd-position digit sum equals 1, where the units digit is position 1.

| item | bound |
|---|---|
| ranges t | below 100 |
| from, to | 0 to 10^8 inclusive |
| judge limit | 1 s, 1536 MB |

Sample:

```
2
1 10
10 100
```

Output:

```
1
9
```

## Idea

Digit DP: `countUpTo(N)` counts numbers from 0 to N whose position-weighted digit sum is exactly 1 by fixing the prefix and trying the next digit with a tight flag. The range answer is `countUpTo(to) - countUpTo(from - 1)`.

## Why It Works

1. Every number up to N is written with leading zeros to N's width, and a leading zero changes neither sum, so each number is represented once.
2. Positions are counted from the right, `location = digitCount - position`, so the parity of a digit is fixed by the representation width.
3. An even location adds the digit to the difference, an odd location subtracts it; the base case accepts difference 1.
4. The tight flag restricts the next digit to N's digit only while the prefix equals N's prefix.
5. Memoizing (position, difference, tight) reuses the suffixes; the difference stays between -45 and 36, shifted by 50 into the table.

| term | meaning |
|---|---|
| `digits` | decimal digits of the bound |
| `difference` | even-position sum minus odd-position sum so far |
| `tight` | whether the prefix matches the bound |

## Code

```cpp
      const int bound = tight ? digits[position] : 9;
      long long total = 0;
      for (int digit = 0; digit <= bound; digit++) {
        const int location = digitCount - position;
        const int next = difference + (location % 2 == 0 ? digit : -digit);
        total += solve(position + 1, next, tight && digit == bound);
      }
      return cached = total;
```

```cpp
  while (caseCount--) {
    long long from, to;
    if (std::scanf("%lld %lld", &from, &to) != 2) return 0;
    std::printf("%lld\n", countUpTo(to) - countUpTo(from - 1));
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| one bound | O(digits * 101 * 2) | O(digits * 101 * 2) |

| measure | Big O |
|---|---|
| time | O(log N * 202) per bound |
| space | O(log N * 202) |
