# PR003004 — Digit Sum (SPOJ)

<https://www.spoj.com/problems/PR003004/>

## Problem

For T pairs `a b` with 0 ≤ a ≤ b ≤ 10^15, print the sum of all digits of all numbers in [a, b].

| item | bound |
|---|---|
| cases | at most 100 |
| a, b | 0 to 10^15 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3
0 10
28 31
1234 56789
```

Output:

```
46
28
1128600
```

## Idea

`digitSumUpTo(n)` counts digit occurrences by decimal position: full cycles of ten contribute `higher * 45 * factor`, the completed part of the current digit contributes its triangular number, and the current digit itself appears `lower + 1` times. The range answer is the difference of prefixes.

## Why It Works

1. In each full cycle of ten at a position, the digits 0..9 appear once, summing to 45.
2. The partial cycle adds `0+1+...+(current-1)` for the completed digits and `current` for each of the `lower+1` occurrences.
3. Summing over positions counts every digit of every number from 0 to n exactly once.
4. Subtracting prefixes gives the closed range.

| term | meaning |
|---|---|
| `higher` | digits above the position |
| `current` | the position digit |
| `lower` | digits below the position |

## Code

```cpp
    const long long higher = value / (factor * 10);
    const long long current = (value / factor) % 10;
    const long long lower = value % factor;
    total += higher * 45 * factor;
    total += current * (current - 1) / 2 * factor;
    total += current * (lower + 1);
    factor *= 10;
```

## Complexity

| phase | time | space |
|---|---|---|
| one value | O(digits) | O(1) |

| measure | Big O |
|---|---|
| time | O(log b) per case |
| space | O(1) |
