# ZUMA - Zuma (SPOJ)

<https://www.spoj.com/problems/ZUMA/>

## Problem

A row of N colored marbles. Touching K or more consecutive marbles of one color makes that whole run vanish, and a marble of any color may be inserted anywhere. Find the minimum number of insertions that lets every marble vanish.

| item | bound |
|---|---|
| N | 1 to 100 |
| K | 2 to 5 |
| colors | 1 to 100 |

Sample:

```
2 5
1 1
```

Output:

```
3
```

## Idea

Interval DP whose state records how many marbles of the left color are already attached to the left end: `memo[left][right][attached]` is the minimum insertions needed to clear `colors[left..right]` when `attached` marbles equal to `colors[left]` sit immediately before it. The leftmost run is either completed right away, by inserting enough marbles to reach K, or it is merged into a later run of the same color after the segment between them is cleared first.

| term | meaning |
|---|---|
| `attached` | marbles of color `colors[left]` glued before position `left` |
| `vanishCount` | K, the run length that vanishes |
| `middle` | cost to clear `colors[left+1..next-1]` |
| `merged` | cost to clear `colors[next..right]` once the left run joins it |

## Why It Works

1. Take any optimal insertion sequence and look at the moment the marble at `left` disappears. It disappears as part of some run of color `colors[left]`.
2. That run either contains no marble to the right of the cleared middle, or contains a first marble `colors[next] == colors[left]` that was separated from `left` by marbles which all vanished earlier.
3. In the first case only the group at `left` is completed, which costs `K - attached - 1` insertions and leaves `colors[left+1..right]` to clear.
4. In the second case the marbles strictly between `left` and `next` are cleared first, and the left run then contributes `attached + 1` marbles to the group at `next`; runs of K or more behave the same, so the count is capped at `K - 1`.
5. Every choice in the recurrence is one of these two cases, so the minimum over them is optimal, and memoization makes each state evaluated once.

## Code

```cpp
int best = std::max(0, vanishCount - attached - 1) +
           minimumInserts(left + 1, right, 0);
for (int next = left + 1; next <= right; next++) {
  if (colors[next] != colors[left]) {
    continue;
  }
  int middle = minimumInserts(left + 1, next - 1, 0);
  int merged = minimumInserts(next, right,
                              std::min(attached + 1, vanishCount - 1));
  best = std::min(best, middle + merged);
}
```

```cpp
int &cached = memo[left][right][attached];
if (cached >= 0) {
  return cached;
}
```

```cpp
std::fill(&memo[0][0][0], &memo[0][0][0] + MAX_N * MAX_N * MAX_K, -1);
std::printf("%d\n", minimumInserts(0, marbleCount - 1, 0));
```

## Complexity

| phase | time | space |
|---|---|---|
| interval DP | O(N² · K · N) | O(N² · K) |

| measure | Big O |
|---|---|
| time | cubic in N, linear in K |
| space | O(N² K) |
