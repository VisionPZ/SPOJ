# NAKANJ — Minimum Knight Moves (SPOJ)

<https://www.spoj.com/problems/NAKANJ/>

## Problem

On an 8 by 8 chessboard, print the minimum number of knight moves between two squares for each of T queries given as `start destination` like `a1 h8`.

| item | bound |
|---|---|
| queries T | 1 to 4096 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3
a1 h8
a1 c2
h8 c3
```

Output:

```
6
1
4
```

## Idea

Each query is a breadth-first search over the 64 squares, with the board indexed as `file + 8*rank`. Eight knight offsets generate the neighbours, and a distance array marks visited squares.

## Why It Works

1. Each legal knight move is one edge, so the path length is the number of moves.
2. Breadth-first search reaches every square in nondecreasing distance, so the first distance recorded for the target is minimal.
3. The distance array doubles as the visited set, so each square enters the queue once.

| term | meaning |
|---|---|
| `distance` | moves from the start, -1 when unvisited |
| `pending` | breadth-first queue |

## Code

```cpp
      for (int direction = 0; direction < 8; direction++) {
        const int nx = x + dx[direction];
        const int ny = y + dy[direction];
        if (nx < 0 || nx >= 8 || ny < 0 || ny >= 8) continue;
        const int next = nx + 8 * ny;
        if (distance[next] >= 0) continue;
        distance[next] = distance[current] + 1;
        pending.push(next);
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one query | O(64 times 8) | O(64) |
| all queries | O(T times 512) | O(64) |

| measure | Big O |
|---|---|
| time | O(T) with a small constant |
| space | O(64) |
