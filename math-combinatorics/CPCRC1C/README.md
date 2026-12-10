# CPCRC1C — Sum of Digits (SPOJ)

<https://www.spoj.com/problems/CPCRC1C/>

## Problem

For each pair `a b` with 0 ≤ a ≤ b ≤ 10^9, print the sum of the digits of all numbers from a to b, ending at `-1 -1`.

| item | bound |
|---|---|
| a, b | 0 to 10^9 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1 10
100 777
-1 -1
```

Output:

```
46
8655
```

## Idea

Let `digitSumUpTo(n)` be the sum of digit sums of 1..n. Count, for each decimal position, how often each digit appears: `higher` full cycles of 0..9 contribute `higher * 45 * factor`, the partial digit `current` contributes `current*(current-1)/2 * factor` for completed digits, and `current` appears `lower + 1` more times. The answer is `digitSumUpTo(b) - digitSumUpTo(a-1)`.

## Why It Works

1. Every number 1..n is counted once, so the difference of prefix sums is the range sum.
2. In a full cycle of ten values at a position, each digit 0..9 appears once, contributing 45 per cycle.
3. The remaining partial cycle contributes the triangular number of completed digits plus the current digit repeated for the lower part.
4. Summing over positions counts each digit of each number exactly once.

| term | meaning |
|---|---|
| `higher` | digits above the position |
| `current` | the position digit |
| `lower` | digits below the position |
| `factor` | the position weight |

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
