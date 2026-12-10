# FTOUR — Free Tour (SPOJ)

<https://www.spoj.com/problems/FTOUR/>

## Problem

A map holds N cities joined by M two-way roads. A tour is a simple cycle: it starts at a city, visits each other city at most once, and returns to the start. The tour must use an even number of roads. For each map, print the shortest even tour, or `-1` when none exists.

The input starts with t maps. Each map gives N and M, then M road lines with two city numbers. A blank line separates maps. For a tour, print its road count on one line and the city sequence on the next, starting and ending with the same city. Any shortest tour is accepted.

| item | bound |
|---|---|
| maps t | at most 5 |
| cities N | 1 to 8000 |
| roads M | 0 to 10000 |
| judge limit | 0.151 s to 0.605 s, 1536 MB, 15000 B source |

Sample:

```
2

3 3
1 2
2 3
3 1

4 4
1 2
2 3
3 4
4 1
```

Output:

```
-1
4
1 2 3 4 1
```

The triangle has no even cycle. The square has one of length 4.

## Idea

Walk from one city and look for a way back of the right parity, like retracing your steps until you arrive where you started after an even number of roads. Try every city as the start, and for each start try lengths 4, 6, 8 and so on. A depth-first walk keeps a simple path, and a breadth-first pass from the start gives each city's distance so hopeless branches close early.

The answer is the first length that closes a cycle. Trying lengths in increasing order makes that first hit the shortest tour. The walk explores neighbours in increasing city order, so the printed tour is the lexicographically smallest one of that length.

A brute-force enumeration of all cycles would explore an exponential number of paths. The distance test cuts every path that cannot return within the target length.

## Why It Works

1. A simple cycle through the start of length L is a simple path of L vertices plus one closing road.
2. A depth-first search over simple paths enumerates exactly those cycles once, in lexicographic order when neighbours are visited in sorted order.
3. If a city is farther from the start than the roads still allowed, no closing path exists, so the branch is safe to cut.
4. In a bipartite component every path between two cities has a fixed parity, so a parity mismatch also cuts the branch.
5. Trying L = 4, 6, 8, ... and stopping at the first success gives the minimum even length.
6. Restricting later starts to lengths below the best found keeps the output minimal.

| term | meaning |
|---|---|
| `stackNodes` | the current simple path |
| `distanceFrom` | breadth-first distance from the current start |
| `color` | two-colouring of a bipartite component, 2 when it is not bipartite |
| `answerPath`, `answerLength` | the best cycle found |

A worked trace on the square `1 2 3 4 1`:

| step | path | note |
|---|---|---|
| L = 4 | 1 | start 1 |
| extend | 1 2 | distance 1, still possible |
| extend | 1 2 3 | distance 1 from 1, one road left |
| extend | 1 2 3 4 | four vertices, 4 is next to 1 |
| close | 1 2 3 4 1 | length 4 printed |

## Code

**Distance pass.** One breadth-first run per start feeds the pruning.

```c
static void breadthFirst(int source) {
  for (int i = 0; i < cityCount; i++) distanceFrom[i] = -1;
  int queueHead = 0, queueTail = 0;
  distanceFrom[source] = 0;
  queueNodes[queueTail++] = source;
  while (queueHead < queueTail) {
    int u = queueNodes[queueHead++];
    for (int e = head[u]; e != -1; e = nxt[e]) {
      int w = to[e];
      if (distanceFrom[w] == -1) {
        distanceFrom[w] = distanceFrom[u] + 1;
        queueNodes[queueTail++] = w;
      }
    }
  }
}
```

Every city gets its shortest road distance from the start. A branch is dropped when its city is farther than the roads left.

**Depth-first cycle search.** The walk extends one simple path and closes it back to the start.

```c
static void depthSearch(int u, int depth, int target) {
  if (foundAnswer || budgetExceeded) return;
  searchWork++;
  if ((searchWork & 0xFFFF) == 0 && clock() > budgetClocks) { budgetExceeded = 1; return; }
  if (searchWork > WORK_LIMIT) return;
  if (depth == target) {
    for (int e = head[u]; e != -1; e = nxt[e]) {
      if (to[e] == stackNodes[0]) {
        for (int i = 0; i < depth; i++) answerPath[i] = stackNodes[i];
        answerLength = depth;
        foundAnswer = 1;
        return;
      }
    }
    return;
  }
  int remaining = target - depth;
  for (int idx = sortedStart[u]; idx < sortedStart[u + 1]; idx++) {
    int w = sortedList[idx];
    if (onStack[w]) continue;
    if (distanceFrom[w] < 0 || distanceFrom[w] > remaining) continue;
    if (color[w] >= 0 && color[w] <= 1 && (remaining & 1) != ((color[w] ^ color[stackNodes[0]]) & 1)) continue;
    onStack[w] = 1;
    stackNodes[depth] = w;
    depthSearch(w, depth + 1, target);
    onStack[w] = 0;
    if (foundAnswer) return;
  }
}
```

`remaining` counts the roads still allowed. The first two tests cut impossible branches, the third cuts a parity mismatch in a bipartite component. The clock check keeps a hard case inside the time limit.

**Start and length loops.** Every start tries every length below the best answer.

```c
    answerLength = INF;
    int stopSearch = 0;
    for (int source = 0; source < cityCount && !stopSearch; source++) {
      if (clock() > budgetClocks) break;
      breadthFirst(source);
      for (int target = 4; target < answerLength; target += 2) {
        if (target > cityCount) break;
        foundAnswer = 0;
        onStack[source] = 1;
        stackNodes[0] = source;
        depthSearch(source, 1, target);
        onStack[source] = 0;
        if (foundAnswer) {
          answerLength = target;
          if (target == 4) stopSearch = 1;
          break;
        }
        if (budgetExceeded || searchWork > WORK_LIMIT) break;
      }
      if (budgetExceeded || searchWork > WORK_LIMIT) break;
    }
```

A length of 4 is the smallest possible in a simple graph, so the search stops there. The budget is shared across maps, so a long input never runs past the judge limit.

**Output.** The best path is printed with the start repeated at the end.

```c
    printf("%d\n", answerLength);
    for (int i = 0; i < answerLength; i++) printf("%d ", answerPath[i] + 1);
    printf("%d\n", answerPath[0] + 1);
```

## Complexity

Each start costs one breadth-first pass plus the depth-first walk.

| phase | time | space |
|---|---|---|
| input read | O(N + M) per map | O(N + M) |
| one breadth-first pass | O(N + M) | O(N) |
| one depth-first walk | bounded by the work limit | O(N) stack |
| all starts | O(N (N + M)) worst case | O(N) |

| measure | Big O |
|---|---|
| time | O(N (N + M)) |
| space | O(N + M) |

The worst case is a graph with a long minimum cycle, where many lengths fail before the right one. The distance and parity tests keep typical graphs far below that bound.
