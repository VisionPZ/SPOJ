# ACPC10D — Tri graphs (SPOJ)

<https://www.spoj.com/problems/ACPC10D/>

## Problem

A tri-graph has N rows and exactly 3 columns with a cost on every vertex. Edges go right, down-left, down and down-right. Find the minimum cost path from the top-middle vertex to the bottom-middle vertex. Input is cases ending with a line containing 0, and the output is `k. n`.

| item | bound |
|---|---|
| rows N | 2 to 100000 |
| cost | abs value below 1000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
4
13 7 5
7 13 6
14 3 12
15 6 16
0
```

Output:

```
1. 22
```

## Idea

Process rows top to bottom keeping the best cost to each of the three columns of the previous row. Within a row, fill left to right, taking the minimum over the reachable columns above and the already-computed column to the left.

## Why It Works

1. Every edge goes to the same row (right) or the next one, so rows are a topological order.
2. The best cost of a vertex is its own cost plus the minimum over its predecessors.
3. Within a row only rightward edges exist, so one left-to-right pass after the vertical step is enough.
4. The answer is the middle column of the last row.

| term | meaning |
|---|---|
| `previous` | best costs of the row above |
| `current` | best costs of the row being filled |
| `infinite` | unreachable sentinel |

## Code

```cpp
      long long current[3];
      current[0] = std::min(previous[0], previous[1]) + cost[0];
      current[1] = std::min(std::min(previous[0], previous[1]),
                           std::min(previous[2], current[0])) + cost[1];
      current[2] = std::min(std::min(previous[1], previous[2]), current[1]) + cost[2];
      for (int column = 0; column < 3; column++) previous[column] = current[column];
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | O(N) per case |
| space | O(1) |
