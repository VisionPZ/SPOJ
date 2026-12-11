# GEOPROB - One Geometry Problem (SPOJ)

<https://www.spoj.com/problems/GEOPROB/>

## Problem

The figure shows one horizontal segment a and three perpendicular segments b, c, d standing on it. Given b, c and d, print the length of a.

| item | bound |
|---|---|
| cases t | at most 300 |
| b, c, d | 0 to 10^200 |
| b, d | strictly less than c |

Sample:

```
2
3 8 5
10 18 12
```

Output:

```
8
14
```

## Idea

The middle perpendicular c is the tallest, and the two slanted segments join its top to the tops of b and d. The base a is the sum of the two excesses of c over the outer perpendiculars:

`a = (c - b) + (c - d) = 2c - b - d`.

Both samples satisfy it: `2*8 - 3 - 5 = 8` and `2*18 - 10 - 12 = 14`.

The values reach 10^200, so the arithmetic runs on decimal strings, not on machine integers.

## Why It Works

1. `b < c` and `d < c`, so `c - b` and `c - d` are non-negative and `a` is their exact sum.
2. Subtraction is always called with the larger operand first (`c` against `b` or `d`), so no negative intermediate appears; a borrow propagates through at most 201 digits.
3. Leading zeros are stripped before arithmetic, so the printed value has no padding.
4. Every input digit is processed once, and the result is exact: no rounding is involved.

| term | meaning |
|---|---|
| `a` | base segment |
| `b`, `c`, `d` | perpendiculars |
| `c - b`, `c - d` | the two excesses summed into `a` |

## Code

```cpp
    const std::string b = strip(bBuffer);
    const std::string c = strip(cBuffer);
    const std::string d = strip(dBuffer);
    const std::string answer = add(subtract(c, b), subtract(c, d));
    std::printf("%s\n", answer.c_str());
```

```cpp
  while (i >= 0) {
    int digit = (left[i] - '0') - borrow - (j >= 0 ? right[j] - '0' : 0);
    if (digit < 0) {
      digit += 10;
      borrow = 1;
    } else {
      borrow = 0;
    }
    result.push_back(static_cast<char>('0' + digit));
    --i;
    --j;
  }
```

## Complexity

With n the number of digits of the largest value (n ≤ 201):

| phase | time | space |
|---|---|---|
| one case | O(n) | O(n) |

| measure | Big O |
|---|---|
| time | O(t * n) |
| space | O(n) |
