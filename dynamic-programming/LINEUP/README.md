# LINEUP - Lineup (SPOJ)

<https://www.spoj.com/problems/LINEUP/>

## Problem

Eleven players must fill the eleven positions of a formation. For every player and position the input gives a strength between 0 and 100, where 0 means the player is not proficient in that position. Assign each player a distinct position, use only positive strengths, and maximise the total strength. The input holds C test cases, each an 11 by 11 table; a player is proficient in at most five positions and at least one valid lineup always exists. The statement gives no bound on C.

```
1
100 0 0 0 0 0 0 0 0 0 0
0 80 70 70 60 0 0 0 0 0 0
0 40 90 90 40 0 0 0 0 0 0
0 40 85 85 33 0 0 0 0 0 0
0 70 60 60 85 0 0 0 0 0 0
0 0 0 0 0 95 70 60 60 0 0
0 45 0 0 0 80 90 50 70 0 0
0 0 0 0 0 40 90 90 40 70 0
0 0 0 0 0 0 50 70 85 50 0
0 0 0 0 0 0 66 60 0 80 80
0 0 0 0 0 0 50 50 0 90 88
```

Output: `970`

## Idea

A lineup is a perfect matching between the eleven players and the eleven positions. Instead of enumerating matchings, do dynamic programming over subsets of positions.

Let `dp[mask]` be the best total strength when the positions in `mask` are already filled. The number of filled positions is `popcount(mask)`, so the player to place next is exactly player `popcount(mask)`: every transition adds one position, hence after k transitions players 0 to k-1 have been placed. From `mask`, try every free position with a positive strength for that player and store the best sum in `mask | (1 << position)`. The answer is `dp[(1 << 11) - 1]`.

A mask has at most 2048 values and each is expanded into at most 11 transitions, so one test case costs a few thousand operations regardless of the strengths.

## Why It Works

1. In a mask of size k the set of used positions is known, and exactly k players have been placed, so the next player is always `popcount(mask)`; no extra state is needed.
2. Every valid lineup is a chain of masks `0, {p0}, {p0, p1}, ..., all`, so the DP reaches the value of every lineup.
3. `dp[mask]` keeps only the best total for that mask, and any continuation from a mask adds the same future strengths whatever the past was, so discarding worse totals for the same mask is safe.
4. Transitions skip zero strengths, so a `0` entry can never be used, and the guaranteed lineup makes the full mask reachable.

## Code

```cpp
        int dp[1 << 11];
        std::fill(dp, dp + (1 << 11), -1);
        dp[0] = 0;
```

```cpp
        for (int mask = 0; mask < (1 << 11); ++mask) {
            if (dp[mask] < 0) continue;
            int player = __builtin_popcount(static_cast<unsigned>(mask));
            if (player == 11) continue;
            for (int position = 0; position < 11; ++position) {
                if (strength[player][position] == 0) continue;
                if (mask & (1 << position)) continue;
                int next = mask | (1 << position);
                int total = dp[mask] + strength[player][position];
                if (total > dp[next]) dp[next] = total;
            }
        }
```

```cpp
                if (scanf("%d", &strength[player][position]) != 1) return 0;
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(2^11 * 11) | O(2^11) |
| C test cases | O(C * 2^11 * 11) | O(2^11 + 11^2) |
