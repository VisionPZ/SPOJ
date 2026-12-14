# DCOWS - Dancing Cows (SPOJ)

<https://www.spoj.com/problems/DCOWS/>

## Problem

Pair each of N bulls with a distinct cow out of M cows (N < M) so that the sum of |B_i - C_j| over the pairs is minimum.

| item | bound |
|---|---|
| N bulls | 1 to 5000 |
| M cows | N+1 to 5000 |
| heights | 1 to 1000000 |

Sample:

```
5 7
10
16
12
10
13
7
17
12
10
9
6
11
```

Output:

```
4
```

## Idea

Sort the bulls and the cows. Let `dp[i][j]` be the minimum cost of pairing the first `i` bulls with cows chosen among the first `j` sorted cows. The `j`-th cow is either left unmatched, `dp[i][j-1]`, or paired with the `i`-th bull, `dp[i-1][j-1] + |B_i - C_j|`. Two rolling rows of `M+1` entries keep only the previous row.

## Why It Works

1. Pairs in an optimal matching never cross: for `b1 <= b2` and `c1 <= c2`, `|b1-c2| + |b2-c1| >= |b1-c1| + |b2-c2|`, so swapping crossed pairs never increases the cost and sorted-order matching is sufficient.
2. `dp[i][j]` enumerates exactly the two possibilities for the `j`-th smallest cow, taking the minimum, so it covers every monotone matching of the first `i` bulls.
3. Row 0 is zero for every `j` because matching no bulls costs nothing; impossible states stay at infinity, and `N < M` guarantees `dp[N][M]` is finite.

## Code

```cpp
  std::sort(bullHeights.begin(), bullHeights.end());
  std::sort(cowHeights.begin(), cowHeights.end());
```

```cpp
      current[cow] = current[cow - 1];
      if (previous[cow - 1] != unreachable) {
        long long candidate =
            previous[cow - 1] +
            std::llabs(bullHeights[bull - 1] - cowHeights[cow - 1]);
        if (candidate < current[cow]) current[cow] = candidate;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| sorting | O(N log N + M log M) | O(N + M) |
| dynamic program | O(N M) | O(M) |

| measure | Big O |
|---|---|
| time | O(N M + (N + M) log(N + M)) |
| space | O(N + M) |
