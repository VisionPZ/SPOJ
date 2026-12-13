# QUEEN - Queen (SPOJ)

<https://www.spoj.com/problems/QUEEN/>

## Problem

A board of n rows and m columns holds one queen on `S`, one target `F` and blocked cells `X`. The queen moves any distance in any of the eight directions, but cannot cross or land on a blocked cell or leave the board. For each of t boards, print the minimum number of moves to reach `F`, or `-1` if it is impossible.

| item | bound |
|---|---|
| cases t | up to 30 |
| n, m | 2 to 1000 |
| time limit | 0.703 s |
| memory limit | 1536 MB |

Sample:

```
3
3 3
S..
...
..F
3 3
S..
XX.
F..
3 3
S..
XXX
..F
```

Output:

```
1
3
-1
```

## Idea

A queen move stays inside one maximal free run of a row, a column, or one of the two diagonal families. Precompute those runs as segments, give every cell its four segment ids, and run BFS over cells. When a cell is popped at distance d, every still-unvisited cell of its four segments is reachable in d+1 moves, so each segment needs to be expanded only once.

Two shortcuts avoid the BFS in most cases: if `S` and `F` share a line with no `X` between them the answer is 1, and on a board without any `X` the answer is 2 when they are not aligned.

## Why It Works

1. Inside one maximal free run any two cells see each other, so a segment reached at distance d offers all its cells at d+1.
2. BFS pops cells in nondecreasing distance, so the first time a segment is expanded it has the smallest distance any of its cells can have; later expansions cannot improve anything.
3. Each cell belongs to exactly four segments (row, column, both diagonals), so all expansions together visit each segment and each cell a constant number of times.
4. The direct-line check is exact for 1 move, and on an empty board a queen always reaches any other cell in at most 2 moves.

| term | meaning |
|---|---|
| segment | maximal run of free cells in one row, column or diagonal |
| `dist` | BFS distance from `S` |

## Code

```cpp
      const bool aligned = si == fi || sj == fj ||
                           si - fi == sj - fj || si - fi == fj - sj;
```

```cpp
          const Segment& seg = segs[family][id];
          auto relax = [&](int u) {
            if (dist[u] < 0) {
              dist[u] = nextDist;
              if (u == finish) {
                answer = nextDist;
              } else {
                queue.push_back(u);
              }
            }
          };
```

```cpp
  bool nextRow(char* out, int count) {
    int written = 0;
    while (written < count) {
      char ch;
      if (!nextChar(ch)) return false;
      if (ch == ' ' || ch == '\n' || ch == '\r' || ch == '\t') continue;
      out[written++] = ch;
    }
    return true;
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| one board | O(n·m) | O(n·m) |
| reading | O(input) | O(1) buffer |

| measure | Big O |
|---|---|
| time | linear in the board size per test |
| space | four segment-id arrays plus distances, O(n·m) |
