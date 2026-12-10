# BEENUMS — Bee Numbers (SPOJ)

<https://www.spoj.com/problems/BEENUMS/>

## Problem

A valid beehive grows from one cell by adding the minimum ring that makes every external cell internal, so its cell counts are the centered hexagonal numbers 1, 7, 19, 37, 61, ... Given N up to 10^9, print Y if N is one of them and N otherwise, ending at -1.

| item | bound |
|---|---|
| N | 1 to 10^9 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
43
1
7
19
15
-1
```

Output:

```
N
Y
Y
Y
N
```

## Idea

The k-th beehive has `3k(k+1) + 1` cells. Setting that equal to N gives `12N - 3 = (6k + 3)^2`, so N is a beehive number exactly when the discriminant is a perfect square whose root is 3 modulo 6.

## Why It Works

1. Each ring adds a full hexagon layer, giving the centered hexagonal formula.
2. Solving `3k^2 + 3k + 1 - N = 0` yields `k = (sqrt(12N-3) - 3)/6`.
3. The integer square root is corrected exactly after the floating estimate, so the test is exact for every N below 10^9.

| term | meaning |
|---|---|
| `discriminant` | `12N - 3` |
| `root` | exact integer square root |

## Code

```cpp
    const long long discriminant = 12 * value - 3;
    long long root = static_cast<long long>(std::sqrt(static_cast<double>(discriminant)));
    while (root * root < discriminant) root++;
    while (root * root > discriminant) root--;
    const bool beehive = root * root == discriminant && (root - 3) % 6 == 0;
    std::printf("%c\n", beehive ? 'Y' : 'N');
```

## Complexity

| phase | time | space |
|---|---|---|
| one value | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(input lines) |
| space | O(1) |
