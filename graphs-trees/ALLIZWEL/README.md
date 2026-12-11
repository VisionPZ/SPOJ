# ALLIZWEL - All Is Well (SPOJ)

<https://www.spoj.com/problems/ALLIZWEL/>

## Problem

Given a grid of at most 100 by 100 characters, decide whether the string `ALLIZZWELL` can be traced as a path of cells, each cell used at most once, where consecutive cells touch by an edge or a corner.

| item | bound |
|---|---|
| cases t | up to 1000 |
| rows, columns | up to 100 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
5
3 6
AWE.QX
LLL.EO
IZZWLL
1 10
ALLIZZWELL
2 9
A.L.Z.E..
.L.I.W.L.
3 3
AEL
LWZ
LIZ
1 10
LLEWZZILLA
```

Output:

```
YES
YES
NO
NO
YES
```

## Idea

Backtracking depth-first search: start from every `A`, then try the eight neighbours matching the next character, marking cells visited and unmarking them when the branch fails. A quick letter-count check rejects impossible grids first.

## Why It Works

1. The target has a fixed order, so the search always knows the next required character.
2. Marking a cell visited forbids reusing it, exactly as the path rule requires.
3. Every possible path starts at some `A` and is explored, so the search is exhaustive.
4. The letter-count precheck is a necessary condition and only skips hopeless grids.

| term | meaning |
|---|---|
| `visited` | cells on the current path |
| `position` | index in the target |
| `available` | letter counts for the precheck |

## Code

```cpp
      if (visited[nextRow][nextColumn] || grid[nextRow][nextColumn] != target[position]) continue;
      visited[nextRow][nextColumn] = true;
      if (search(nextRow, nextColumn, position + 1)) return true;
      visited[nextRow][nextColumn] = false;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | exponential in the worst case, pruned by the target | O(rows times columns) |

| measure | Big O |
|---|---|
| time | O((rows times columns) times branching^10) worst case |
| space | O(rows times columns) |
