# HOTELS — Hotels Along the Croatian Coast (SPOJ)

<https://www.spoj.com/problems/HOTELS/>

## Problem

Given N hotel values and a budget M, find the largest sum of a contiguous run of hotels that does not exceed M.

| item | bound |
|---|---|
| N | up to 300000 |
| M | below 2^31 |
| values | below 10^6 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
5 12
2 1 3 4 5
```

Output:

```
12
```

## Idea

All values are nonnegative, so a sliding window works: extend the right end, and while the sum exceeds M drop hotels from the left. Every window sum is a candidate, and the best is the answer.

## Why It Works

1. With nonnegative values, the sum of a window only grows when extended right and only shrinks when trimmed left.
2. For each right end, the window after trimming is the longest affordable run ending there, and it has the largest sum among affordable runs ending there.
3. Every affordable run is considered at its right end, so the maximum is found.

| term | meaning |
|---|---|
| `sum` | current window total |
| `left` | window start |
| `best` | largest affordable window sum |

## Code

```cpp
  for (int right = 0; right < hotelCount; right++) {
    sum += values[right];
    while (sum > budget && left <= right) {
      sum -= values[left];
      left++;
    }
    if (sum > best) best = sum;
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| whole array | O(N) | O(N) for the values |

| measure | Big O |
|---|---|
| time | O(N) |
| space | O(N) |
