# DOMINO1 - Domino (SPOJ)

<https://www.spoj.com/problems/DOMINO1/>

## Problem

N domino tiles, each a string of white (B) and black (C) squares. Build the longest chain using each tile at most once and without rotating it: the last square of a tile must match the first square of the next one. The score is the total number of squares in the chain.

| item | bound |
|---|---|
| N | up to 100 |
| tile length | 1 to 100 |

Sample:

```
4
CB
BCC
BBCC
BCBBC
```

Output:

```
11
```

## Idea

A tile is a directed edge from its first colour to its last colour, weighted by its length. A chain is a trail in this two-vertex multigraph. Tiles that start and end in the same colour are loops and are always usable once their vertex is visited. The remaining tiles alternate between `B->C` and `C->B`, so with `k` tiles in one direction and `m` in the other, a trail uses at most `min(k, m+1)` and `min(m, k+1)` of them; keep the longest ones. If no crossing tile exists, only the loops of one colour can be used.

## Why It Works

1. Touching squares match exactly when the end colour of one tile equals the start colour of the next, which is a walk in the two-vertex graph.
2. A loop leaves the current vertex unchanged, so every loop at a visited vertex can be appended without affecting the rest of the trail.
3. Crossing tiles must alternate direction, starting with `B->C` from B or `C->B` from C: this bounds the counts by `min(k, m+1)` and `min(m, k+1)`.
4. Any such alternating selection can be walked in order, and all weights are positive, so dropping the shortest excess tiles is optimal.
5. Without crossing tiles the walk stays on one vertex, leaving the better of the two loop sums.

| term | meaning |
|---|---|
| `whiteLoops` | total length of tiles starting and ending at B |
| `blackLoops` | total length of tiles starting and ending at C |
| `whiteToBlack` | lengths of tiles B to C |
| `blackToWhite` | lengths of tiles C to B |

## Code

```cpp
    if (first == last) {
      if (first == 'B') {
        whiteLoops += length;
      } else {
        blackLoops += length;
      }
    } else if (first == 'B') {
      whiteToBlack.push_back(length);
    } else {
      blackToWhite.push_back(length);
    }
```

```cpp
    int useWhiteToBlack = std::min(static_cast<int>(whiteToBlack.size()),
                                   static_cast<int>(blackToWhite.size()) + 1);
    int useBlackToWhite = std::min(static_cast<int>(blackToWhite.size()),
                                   static_cast<int>(whiteToBlack.size()) + 1);
```

## Complexity

| phase | time | space |
|---|---|---|
| read and classify | O(N) | O(N) |
| sort crossing tiles | O(N log N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N log N) |
| space | O(N) |
