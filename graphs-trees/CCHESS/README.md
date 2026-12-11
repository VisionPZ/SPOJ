# CCHESS - Chess (SPOJ)

<https://www.spoj.com/problems/CCHESS/>

## Problem

A knight moves on an 8x8 board with squares indexed (0..7, 0..7) from the bottom left. Moving from (a, b) to (c, d) costs a*c + b*d bucks. For every test case read until EOF, print the cheapest total cost to travel from the start square to the destination, or -1 when unreachable.

| item | bound |
|---|---|
| board | 8 x 8 |
| test cases | 100 to 150, read until EOF |
| coordinates | 0 to 7 each |
| judge limit | 1 s, 1536 MB |

Sample:

```
2 5 5 2
4 7 3 2
1 2 3 4
```

Output:

```
42
78
18
```

## Idea

The board has only 64 squares, so run Dijkstra from the start square once per test case. Each of the eight knight moves is an edge whose weight is `x*nx + y*ny` for the current square (x, y) and the target square (nx, ny). Edge weights are never negative, so the first time the destination is settled its distance is the minimum.

## Why It Works

1. Every legal knight move from (x, y) to (nx, ny) costs exactly `x*nx + y*ny`, which is non-negative.
2. Dijkstra settles nodes in non-decreasing distance order, so the destination's distance is final when popped.
3. The board is finite and connected for a knight, so the only unreachable case is a malformed square, answered with -1.
4. One Dijkstra run costs O(64 log 64), independent of the number of test cases.

| term | meaning |
|---|---|
| `dist` | cheapest cost found so far for each square |
| `pq` | min-heap of (cost, square) candidates |
| `inf` | sentinel for an unreached square |

## Code

```cpp
            for (const auto &move : moves) {
                const int nx = x + move[0];
                const int ny = y + move[1];
                if (nx < 0 || nx > 7 || ny < 0 || ny > 7) {
                    continue;
                }
                const int next_cost = cost + x * nx + y * ny;
```

```cpp
        const int answer = dist[c * 8 + d];
        if (answer == inf) {
            std::printf("-1\n");
        } else {
            std::printf("%d\n", answer);
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(64 log 64) | O(64) |
| all cases | O(T * 64 log 64) | O(64) |
