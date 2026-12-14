# ALCATRAZ3 - The Honeycomb Maze (SPOJ)

<https://www.spoj.com/problems/ALCATRAZ3/>

## Problem

A honeycomb maze is an N x M grid of `.` open blocks and `*` blocked blocks. From a block `(x, y)` the walker may move to `(x-1, y)`, `(x+1, y)`, `(x, y+1)` or `(x, y-1)`. Starting from a given block, decide whether he can return to it after at least `k` moves without visiting any block twice.

Input: one line with `N M`, one line with `k`, one line with the 1-based start coordinates, then N grid rows. Output: `YES` or `NO`.

| item | bound |
|---|---|
| N, M | 1 to 100 |
| grid | N x M characters |
| k | read as a 64-bit integer |
| time limit | 1 s |
| memory limit | 1536 MB |
| source limit | 50000 B |

Sample input:

```
5 5
14
1 2
...**
*...*
*....
.*...
.*..*
```

Sample output:

```
YES
```

## Idea

The route is a simple cycle through the start block, and finding the longest such cycle is the longest-path problem, which has no known polynomial algorithm. The solution is an exact backtracking search: walk simple paths out of the start block, close the cycle when the start is adjacent again, and stop at the first cycle with at least `k` moves.

Three facts keep the search small:

1. A cycle of L moves touches L distinct blocks, so `k` larger than the number of open blocks is impossible.
2. Every block of a cycle keeps at least two neighbours inside the cycle, so it survives iterative removal of blocks with degree at most one. A cycle through the start lives inside the start's component of that 2-core.
3. For k at most 2 the two-move return over one edge is the whole answer.

Neighbours are tried straight ahead first, then the remaining directions by fewest onward options (Warnsdorff), which reaches long cycles in open mazes quickly.

## Why It Works

1. At depth d the search holds a simple path of d edges from the start, with all its blocks marked visited.
2. When a neighbour is the start block, the path plus that edge is a simple cycle of d+1 moves; it is accepted exactly when d+1 is at least `k`.
3. Every simple cycle through the start appears as one such path, so exhausting the search without acceptance proves `NO`, and a full search is only cut short by the bounds below, each of which is sound.
4. The open-block bound holds because a cycle never repeats a block.
5. The 2-core bound holds because peeling never removes a cycle block, so no cycle can be longer than the start's 2-core component.
6. The direction ordering only permutes the children of a node; the visited set is restored on every return, so no branch is skipped.

| term | meaning |
|---|---|
| `visited` | blocks on the current path |
| `depth` | moves made so far |
| `requiredMoves` | the minimum cycle length `k` |
| `coreComponentSize` | size of the start's 2-core component |

## Code

**Closing the cycle.** A neighbour equal to the start ends the path when it is long enough; otherwise it is just another unvisited block to extend.

```cpp
    if (candidate == startCell) {
      if (depth + 1 >= requiredMoves) {
        found = true;
        visited[cell] = false;
        return;
      }
    } else if (cells[candidate] != '*' && !visited[candidate]) {
      next[nextCount++] = candidate;
    }
```

**Ordering the children.** Straight ahead is tried first, the other three directions are sorted by how few unvisited neighbours they lead to.

```cpp
  for (int index = 1; index < nextCount; ++index) {
    int value = next[index];
    int options = unvisitedNeighbors(value);
    int position = index - 1;
    while (position >= 1 && unvisitedNeighbors(next[position]) > options) {
      next[position + 1] = next[position];
      --position;
    }
    next[position + 1] = value;
  }
```

**Sound cut-offs before the search.** Count-based bound, two-move case and 2-core bound.

```cpp
  if (requiredMoves > openCells) {
    std::printf("NO\n");
    return 0;
  }
  if (requiredMoves <= 2) {
    std::printf("%s\n", unvisitedNeighbors(startCell) > 0 ? "YES" : "NO");
    return 0;
  }
  if (requiredMoves > coreComponentSize()) {
    std::printf("NO\n");
    return 0;
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| reading and 2-core bound | O(N x M) | O(N x M) |
| backtracking search | exponential in the worst case | O(N x M) for the path |

| measure | Big O |
|---|---|
| time | O((N x M) x 2^(N x M)) worst case, fast on maze-shaped inputs |
| space | O(N x M) |

The search is exponential because the problem contains longest-path; the bounds and the ordering make the measured suite finish in milliseconds, with the deepest case a 5050-block corridor.
