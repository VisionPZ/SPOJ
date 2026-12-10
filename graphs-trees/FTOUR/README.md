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

Grow a path from one city and look for a way back, like retracing your steps until you arrive where you started after an even number of roads. Two passes share the work.

First a breadth-first sweep from every city, following the Itai-Rodeh rule: when a road joins a city at level d with one at level d+1, the tree paths plus that road close an even cycle of at most 2(d+1) roads. That gives a good upper bound fast. Then a depth-first walk tries lengths 4, 6, 8 and so on below that bound, keeping a simple path and cutting any branch too far from the start to return. The first length that closes wins, and the walk visits neighbours in increasing order, so the printed tour is the smallest one of that length.

A brute-force enumeration of all cycles would explore an exponential number of paths. The level rule, the distance test and the parity test keep both passes near the O(N (N + M)) bound.

## Why It Works

1. A simple cycle through a city of length L is a simple path of L vertices plus one closing road.
2. In a breadth-first tree, a non-tree road joining levels d and d+1 closes an even cycle from the two tree paths.
3. The rhopath is made simple by cutting the shared prefix above the lowest common ancestor.
4. A depth-first search over simple paths enumerates exactly the cycles once, in lexicographic order when neighbours are visited in sorted order.
5. If a city is farther from the start than the roads still allowed, no closing path exists, so the branch is safe to cut.
6. In a bipartite component every path between two cities has a fixed parity, so a parity mismatch also cuts the branch.
7. Every candidate is rotated to its smallest city and oriented to the smaller neighbour, so the printed tour is canonical.

| term | meaning |
|---|---|
| `bestBound` | upper bound from the Itai-Rodeh sweep |
| `considerCycle` | canonical comparison and replacement |
| `stackNodes` | the current simple path |
| `distanceFrom` | breadth-first distance from the current start |
| `color` | two-colouring, 2 when the component is not bipartite |

A worked trace on the square `1 2 3 4 1`:

| step | path | note |
|---|---|---|
| sweep | level 1 | starts 1, neighbours 2 and 4 |
| road 2-3 | levels 1, 2 | even cycle bound 4 |
| walk L = 4 | 1 | start 1 |
| extend | 1 2 3 4 | four vertices, 4 is next to 1 |
| close | 1 2 3 4 1 | length 4 printed |

## Code

**Itai-Rodeh sweep.** One breadth-first pass per start gives the upper bound and a first tour.

```c
static void itaiRodehPass(void) {
  int bestBound = INF;
  int found = 0;
  for (int v = 0; v < cityCount; v++) skipTree[v] = 0;
  for (int source = 0; source < cityCount; source++) {
    if (skipTree[source]) continue;
    for (int i = 0; i < cityCount; i++) level[i] = -1;
    int queueHead = 0, queueTail = 0;
    level[source] = 0;
    parentNode[source] = -1;
    queueNodes[queueTail++] = source;
    int hasCycle = 0;
    int hitU = -1, hitW = -1;
    while (queueHead < queueTail && hitU == -1) {
      int u = queueNodes[queueHead++];
      for (int e = head[u]; e != -1; e = nxt[e]) {
        int w = to[e];
        if (w == parentNode[u]) continue;
        if (level[w] == -1) {
          level[w] = level[u] + 1;
          parentNode[w] = u;
          if (2 * level[w] > bestBound) {
            hasCycle = 1;
            queueHead = queueTail;
            break;
          }
          queueNodes[queueTail++] = w;
        } else if (parentNode[w] != u) {
          hasCycle = 1;
          if (level[w] == level[u] + 1) {
            hitU = u;
            hitW = w;
            break;
          }
        }
      }
    }
    if (!hasCycle) {
      for (int u = 0; u < cityCount; u++)
        if (level[u] >= 0) skipTree[u] = 1;
    }
    if (hitU != -1 && 2 * level[hitW] < bestBound) {
      bestBound = 2 * level[hitW];
      savedU = hitU;
      savedW = hitW;
      memcpy(savedParent, parentNode, cityCount * sizeof(int));
      memcpy(savedLevel, level, cityCount * sizeof(int));
      found = 1;
    }
    if (bestBound == 4) break;
  }
  if (!found) return;
  storeCycle(savedU, savedW);
}
```

A tree component is skipped after one pass. The sweep stops at length 4, the smallest possible. `storeCycle` rebuilds the tree paths down from their lowest common ancestor, so the tour is simple.

**Canonical comparison.** Every candidate is normalized before it can replace the best.

```c
  if (length > answerLength) return;
  if (length == answerLength && answerPath[0] != -1) {
    int better = 0;
    for (int i = 0; i < length; i++) {
      if (canonical[i] != answerPath[i]) {
        better = canonical[i] < answerPath[i];
        break;
      }
    }
    if (!better) return;
  }
  for (int i = 0; i < length; i++) answerPath[i] = canonical[i];
  answerLength = length;
```

A shorter cycle always wins, and an equal one wins only when its sequence is smaller. That keeps the output independent of which pass found it.

**Depth-first refinement.** A simple path is extended and cut by distance and parity.

```c
static void depthSearch(int u, int depth, int target) {
  if (foundAnswer || budgetExceeded) return;
  searchWork++;
  if ((searchWork & 0xFFFF) == 0 && clock() > budgetClocks) { budgetExceeded = 1; return; }
  if (searchWork > WORK_LIMIT) return;
  if (depth == target) {
    for (int e = head[u]; e != -1; e = nxt[e]) {
      if (to[e] == stackNodes[0]) {
        for (int i = 0; i < depth; i++) foundPath[i] = stackNodes[i];
        foundLength = depth;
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

**Search loop.** The walk refines every length up to the current bound.

```c
    answerPath[0] = -1;
    answerLength = INF;
    itaiRodehPass();

    searchWork = 0;
    budgetExceeded = 0;
    int mapsLeft = mapCount - mapIndex;
    clock_t share = (runDeadline > clock()) ? (runDeadline - clock()) / mapsLeft : 0;
    budgetClocks = clock() + share;
    for (int source = 0; source < cityCount && !budgetExceeded; source++) {
      if (clock() > budgetClocks) break;
      breadthFirst(source);
      for (int target = 4; target <= answerLength; target += 2) {
        if (target > cityCount) break;
        foundAnswer = 0;
        onStack[source] = 1;
        stackNodes[0] = source;
        depthSearch(source, 1, target);
        onStack[source] = 0;
        if (foundAnswer) considerCycle(foundPath, foundLength);
        if (budgetExceeded || searchWork > WORK_LIMIT) break;
      }
    }
```

The sweep result seeds the bound, so the walk only looks at lengths that can improve or normalize it. The budget is shared across maps, so a long input never runs past the judge limit.

## Complexity

Each start costs one breadth-first pass, and the walk is bounded by the work limit.

| phase | time | space |
|---|---|---|
| input read | O(N + M) per map | O(N + M) |
| Itai-Rodeh sweep | O(N (N + M)) worst case | O(N) |
| depth-first walk | bounded by the work limit | O(N) stack |
| output | O(answer length) | block buffer |

| measure | Big O |
|---|---|
| time | O(N (N + M)) |
| space | O(N + M) |

The worst case is a graph with a long minimum cycle, where many lengths fail before the right one. The level rule, the distance test and the parity test keep typical graphs far below that bound.
