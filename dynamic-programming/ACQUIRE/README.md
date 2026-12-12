# ACQUIRE - Land Acquisition (SPOJ)

<https://www.spoj.com/problems/ACQUIRE/>

## Problem

A farmer owns N rectangular plots and buys them in groups: a group costs its widest width times its longest length. Find the minimum total cost that buys every plot.

Input: one integer N, then N lines with the width and length of each plot. Output: the minimum total cost.

| item | bound |
|---|---|
| N | 1 to 50000 |
| width, length | 1 to 1000000 |
| answer | at most 10^12 |
| time limit | 1 s |
| source limit | 50000 B |

Sample:

```
4
100 1
15 15
20 5
1 100
```

Output:

```
500
```

## Idea

A plot that is no wider and no longer than another plot in its group is free: the group pays for its widest width and its longest length, so such a plot adds nothing. Drop it first, like crossing off a shopping list item that another item already covers.

What remains is a staircase: sorted by width, the lengths fall. A group of consecutive plots then costs width of the last times length of the first, so the only choice is where to cut. That choice is a one-dimensional DP, solved with the convex hull trick: each candidate cut is a line with slope `length` and intercept `dp`.

Every plot enters and leaves the hull once, so the DP is amortized O(1) per plot after an O(N log N) sort. The naive way tries every cut for every prefix, O(N^2), which is 2.5 billion steps at N = 50000.

## Why It Works

1. A group pays only for its widest width and its longest length, so a plot dominated in both dimensions never changes a price.
2. Sorting by width descending and keeping a plot only when its length beats every wider plot leaves no dominated pair.
3. The kept plots, reversed, have increasing width and decreasing length, so a group of plots i..j costs width[j] * length[i].
4. dp[i] = min over k < i of dp[k] + width[i-1] * length[k] is a minimum over lines y = length[k] * x + dp[k] at x = width[i-1].
5. Widths increase, so queries x increase; lengths fall, so slopes fall. A deque keeps the lower envelope, and the best line for the current x is at the front.

| term | meaning |
|---|---|
| dp[i] | minimum cost for the first i kept plots |
| width[i-1] | query x, the widest plot in the prefix |
| length[k], dp[k] | slope and intercept of line k |

Worked example on the sample. Sorted by width descending: (100,1), (20,5), (15,15), (1,100); all four survive; reversed: (1,100), (15,15), (20,5), (100,1).

- dp[1] = 1 * 100 = 100
- dp[2] = min(15 * 100, 100 + 15 * 15) = 325
- dp[3] = min(20 * 100, 100 + 20 * 15, 325 + 20 * 5) = 400
- dp[4] = min(100 * 100, 100 + 100 * 15, 325 + 100 * 5, 400 + 100 * 1) = 500

## Code

Sorting widest first so dominated plots come later:

```cpp
  std::sort(plots.begin(), plots.end(), [](const Plot& left, const Plot& right) {
    if (left.width != right.width) return left.width > right.width;
    return left.length > right.length;
  });
```

Keeping only plots that extend the staircase:

```cpp
  for (const Plot& plot : plots) {
    if (plot.length > longest) {
      longest = plot.length;
      stair.push_back(plot);
    }
  }
```

Reading the best line for the current width:

```cpp
    while (hull.size() >= 2 && valueAt(hull[1], x) <= valueAt(hull[0], x))
      hull.pop_front();
    best[index] = valueAt(hull[0], x);
```

Dropping a line that can never win again:

```cpp
      while (hull.size() >= 2 &&
             redundant(hull[hull.size() - 2], hull.back(), next))
        hull.pop_back();
```

## Complexity

| phase | time | space |
|---|---|---|
| sort | O(N log N) | O(N) |
| prune | O(N) | O(N) |
| hull DP | O(N) | O(N) |
| total | O(N log N) | O(N) |

Big O: time O(N log N), space O(N). The naive DP tries every group start for every prefix, O(N^2) time, which is too slow at N = 50000.
