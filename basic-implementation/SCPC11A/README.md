# SCPC11A - Grey Area (SPOJ)

<https://www.spoj.com/problems/SCPC11A/>

## Problem

Dr. Grey's histogram has uniform intervals of width `w` starting at 0, bar heights proportional to the number of values in each interval, and a darkness that falls linearly from 1 at the leftmost bar to 0 at the rightmost. Ink is the sum of bar area times darkness, plus a fixed 0.01 per histogram; print it with 6 decimals for each dataset, ending at a line with `0 0`.

| item | bound |
|---|---|
| values per dataset | 1 ≤ n ≤ 100 |
| interval width | 10 ≤ w ≤ 50 |
| values | 0 ≤ vi ≤ 100, maximum value at least w |
| judge limit | 2.299 s, 1536 MB, 50000 B source |

Sample:

```
3 50
100
0
100
3 50
100
100
50
10 10
1
2
3
4
5
16
17
18
29
30
0 0
```

Output:

```
0.510000
0.260000
1.476667
```

## Idea

A value `v` belongs to interval `v / w`, so a dataset has `k = max(v) / w + 1` intervals. With `c[i]` the count in interval `i` and `M` the largest count, the tallest bar is normalized to height 1, giving ink = `0.01 + sum(c[i] / M * (k - 1 - i) / (k - 1))`.

## Why It Works

1. Integer division puts `v` in interval `v / w`, and the rightmost interval holds the maximum value, so `k = max / w + 1`; the guarantee `max ≥ w` makes `k ≥ 2`.
2. Heights are proportional to counts with the highest bar fixed, so height `i` is `c[i] / M`.
3. Darkness decreases at the same rate from 1 to 0 across `k` bars, so bar `i` has darkness `(k - 1 - i) / (k - 1)`.
4. Bar width is constant and cancels against the unit highest bar, so ink per bar is height times darkness, and the 0.01 overhead completes the total.

| term | meaning |
|---|---|
| `counts` | values per interval |
| `peak` | largest count, the tallest bar |
| `intervals` | number of bars, `maximum / w + 1` |

## Code

```cpp
    int intervals = maximum / w + 1;
    int peak = 0;
    for (int index = 0; index < intervals; index++) {
      if (counts[index] > peak) peak = counts[index];
    }
```

```cpp
    double ink = 0.01;
    for (int index = 0; index < intervals; index++) {
      ink += (double)counts[index] / peak * (intervals - 1 - index) / (intervals - 1);
    }
    std::printf("%.6f\n", ink);
```

## Complexity

| phase | time | space |
|---|---|---|
| one dataset | O(n) | O(1) |

| measure | Big O |
|---|---|
| time | O(n) per dataset |
| space | O(1), at most 11 counters |
