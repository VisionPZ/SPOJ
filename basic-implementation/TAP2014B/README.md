# TAP2014B - Balanced base-3 (SPOJ)

<https://www.spoj.com/problems/TAP2014B/>

## Problem

Write the positive integer N in balanced base-3, where the digits are `0`, `+` (1) and `-` (-1), and the printed string never starts with `0`.

| item | bound |
|---|---|
| cases T | 1 to 200 |
| N | 1 to 1000 |
| judge limits | 1 s, 1536 MB |

Sample:

```
2
123
729
```

Output:

```
+----0
+000000
```

## Idea

The remainder of N modulo 3 picks the last digit. A remainder of 0 leaves the digit `0`, a remainder of 1 gives `+` and a remainder of 2 gives `-`; in the last two cases the quotient is adjusted by `(N-1)/3` or `(N+1)/3` so the digit carries exactly into the next position. Repeating until the value is 0 yields the digits from least to most significant, which are printed in reverse.

## Why It Works

1. Every integer N satisfies `N = 3*q + r` with `r` in `{0,1,2}`.
2. For `r = 0`, `N = 3*q` is exactly digit `0` followed by the representation of `q`.
3. For `r = 1`, `N = 3*((N-1)/3) + 1` is exactly digit `+` followed by the representation of `(N-1)/3`.
4. For `r = 2`, `N = 3*((N+1)/3) - 1` is exactly digit `-` followed by the representation of `(N+1)/3`.
5. The adjusted quotient is smaller than N for every N >= 1, so the loop terminates; the last nonzero digit is never `0`, so the printed string has no leading `0`.
6. Each step fixes one digit, so the representation is unique.

| term | meaning |
|---|---|
| `remainder` | `value % 3`, the next digit |
| `length` | number of digits collected so far |

## Code

```cpp
    do {
      int remainder = value % 3;
      if (remainder == 0) {
        digits[length++] = '0';
        value /= 3;
      } else if (remainder == 1) {
        digits[length++] = '+';
        value = (value - 1) / 3;
      } else {
        digits[length++] = '-';
        value = (value + 1) / 3;
      }
    } while (value != 0);
```

```cpp
    for (int index = length - 1; index >= 0; index--) {
      std::putchar(digits[index]);
    }
    std::putchar('\n');
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log N) digits | O(log N) buffer |

| measure | Big O |
|---|---|
| time | O(T log N) |
| space | O(log N) |
