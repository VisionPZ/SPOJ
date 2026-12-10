# SILVER — Silver Bar (SPOJ)

<https://www.spoj.com/problems/SILVER/>

## Problem

A silver bar of length n must cover n days of payment, where each day the creditor may also give silver back. Print the minimum number of cuts needed, for each n until a line with 0.

| item | bound |
|---|---|
| n | 0 to 19999 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1
5
3
0
```

Output:

```
0
2
1
```

## Idea

With k cuts the bar becomes k+1 pieces, and the best pieces are powers of two 1, 2, 4, ... because they can form every amount up to their sum `2^(k+1) - 1`. So the answer is the smallest k with `2^(k+1) - 1 >= n`, which is `floor(log2(n))`.

## Why It Works

1. Any payment schedule exchanges silver, so the creditor's holding on day d is some subset sum of the pieces.
2. k+1 pieces have at most `2^(k+1)` subset sums, so they cannot cover n+1 amounts (0 to n) unless `2^(k+1) >= n+1`.
3. Powers of two achieve every amount up to `2^(k+1) - 1`, so the bound is tight when n fits.
4. `floor(log2(n))` is exactly the smallest such k.

| term | meaning |
|---|---|
| `length` | the bar length n |
| `cuts` | number of cuts, one less than the piece count |

## Code

```cpp
    int cuts = 0;
    while ((1 << (cuts + 1)) <= length) cuts++;
    std::printf("%d\n", cuts);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log n) | O(1) |

| measure | Big O |
|---|---|
| time | O(input lines) with a tiny factor |
| space | O(1) |
