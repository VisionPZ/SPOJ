# GONESORT - Sorting Books (SPOJ)

<https://www.spoj.com/problems/GONESORT/>

## Problem

A shelf holds `b` numbered books. One move takes any book off the shelf and puts it at the front or at the back. For each of `t` shelves, output the minimum number of moves that leaves the shelf sorted.

| item | bound |
|---|---|
| shelves | `t` up to 100 |
| books per shelf | not stated, handled up to millions |
| serial numbers | 0 to 10^7 |
| source limit | 20000 bytes |

Sample:

```
3
7
2 3 1 7 4 5 6
5
1 2 3 4 5
6
6 5 4 3 2 1
```

Output:

```
2
0
5
```

## Idea

Books that are never moved keep their relative order and, in the final sorted shelf, occupy one contiguous block of positions. So the answer is `b - L`, where `L` is the longest contiguous range of sorted positions that already appears as a subsequence of the shelf.

Equal serial numbers are merged into one group ranked by value, and each group keeps the sorted list of its positions. A block is a suffix of its first group, whole middle groups and a prefix of its last group. Matching greedily with the earliest occurrence is optimal, so a group with all its copies can follow the previous group only when its first occurrence is after the previous group's last occurrence. Runs of such groups are chained in `reach`, and every possible suffix length of the first group is tried.

## Why It Works

1. Every moved book lands at an end, so the untouched books form a contiguous segment of the sorted shelf, which gives the lower bound `moves >= b - L`.
2. Conversely, any contiguous segment that is a subsequence can be left untouched: books below it go to the front, books above it go to the back, and `b - L` moves suffice.
3. For a fixed segment, the greedy subsequence match (earliest occurrence for each value in increasing order) succeeds whenever any match exists, so the extension test is exact.
4. A middle group must contribute all its copies, hence it can be included exactly when its first occurrence lies after the previous group's last occurrence; the `reach` chain captures maximal runs of that relation.

| term | meaning |
|---|---|
| `flat` | positions of the shelf ordered by book value |
| `offset` | start of each value group in `flat` |
| `reach` | last group of the maximal chain starting at a group |

## Code

```cpp
    for (int v = 1; v < distinct; v++) {
      chain[static_cast<std::size_t>(v)] =
          first[static_cast<std::size_t>(v)] > last[static_cast<std::size_t>(v) - 1] ? 1 : 0;
    }
```

```cpp
        if (first[static_cast<std::size_t>(start) + 1] > end) {
          int stop = start + 2 < distinct ? reach[static_cast<std::size_t>(start) + 2] : start + 1;
          if (stop < start + 1) stop = start + 1;
          int total = taken + prefix[static_cast<std::size_t>(stop) + 1] -
                      prefix[static_cast<std::size_t>(start) + 1];
```

```cpp
          best = std::max(best, taken + extra);
```

## Complexity

| phase | time | space |
|---|---|---|
| one shelf | O(b log b) | O(b) |
| all shelves | O(sum of b log b) | O(b) |

| measure | Big O |
|---|---|
| time | O(b log b) per shelf |
| space | O(b) |
