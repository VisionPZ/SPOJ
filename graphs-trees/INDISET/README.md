# INDISET — Find all independent nodes (SPOJ)

<https://www.spoj.com/problems/INDISET/>

## Problem

Given an undirected graph, pick as many nodes as possible so no edge connects any two chosen nodes. Print the chosen 1-based node indices on one line separated by single spaces.

The first line gives node count and edge count. Each remaining line gives one undirected edge as two 1-based node indices. Output one line listing distinct valid independent nodes in any order, separated by single spaces.

The bounds from the statement:

| Item | Bound |
|---|---|
| Nodes | `3` to `2000` |
| Edges | `3` to `40000` |
| Node labels | `1` to `n`, unordered |
| Time limit | `0.200s` to `1.799s` (Cube) |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The `200 ms` floor drives both the exact kernelizer and the capped local search budget.

The sample case:

```
6 7
1 2
1 5
2 3
2 5
3 4
3 6
5 6
```

```
1 4 6
```

## Idea

Think of seating guests at a party so no two rivals share a table. First apply exact shrinking rules that lock in safe seats, then split the graph into pieces and solve easy pieces exactly. On hard pieces, slide one seated guest out for a fresh rival with configuration checking, then run fast bitset `(1, 2)`-swaps and small forced kicks.

This program pairs exact reductions (low-degree folding, neighbor domination, degree-3 twins, and unconfined removal) with exact component solvers (Hopcroft-Karp bipartite matching and complement bitset branch-and-bound). Remaining components run configuration-checked `(1, 1)` plateau moves guided by oldest move age, capped bitset `(1, 2)`-swaps, and low-tightness forced kicks.

A naive greedy picker freezes at the first maximal set, while full exponential search stalls on sparse graphs near `2000` nodes.

## Why It Works

Exact rules shrink the graph and keep the maximum size intact.

1. A degree-0 node has no conflicts, so including it is always safe.
2. A degree-1 node replaces its lone neighbor without losing size.
3. A degree-2 node in a triangle replaces both neighbors; otherwise folding merges its two neighbors and preserves `alpha(G) = alpha(G') + 1`.
4. If `u` and `v` share an edge and `N[u]` lies inside `N[v]`, deleting `v` preserves the maximum size.
5. Non-adjacent degree-3 twins with the same neighbors either enter together or fold into one merged node.
6. An unconfined node forces a contradiction when assumed inside every maximum set, so deleting it is safe.
7. Bipartite components solve exactly by maximum matching and Konig's theorem.
8. Small or dense components convert to maximum clique on the complement graph, where greedy bitset coloring prunes branches fast.

The main arrays and counters inside the solver:

| Term | Meaning |
|---|---|
| `tightness[v]` | count of neighbors of `v` inside the current independent set |
| `tightXor[v]` | bitwise XOR of neighbors of `v` inside the set |
| `confFlag[v]` | configuration flag blocking re-entry until a neighbor leaves |
| `lastMoveAge[v]` | step number when `v` last joined or left the set |
| `foldStack` | undo stack restoring degree-2 and degree-3 twin folds |
| `totalSearchBudget` | fixed operation cap keeping execution fast and deterministic |

When `tightness[v]` equals `1`, `tightXor[v]` gives its unique blocker in constant time.

A traced run on the sample graph:

```
Sample graph: 6 nodes, 7 edges
  node 1: degree 2, neighbors [2, 5]
  node 2: degree 3, neighbors [1, 3, 5]
  node 3: degree 3, neighbors [2, 4, 6]
  node 4: degree 1, neighbors [3]
  node 5: degree 3, neighbors [1, 2, 6]
  node 6: degree 2, neighbors [3, 5]
Optimal independent set: [1, 4, 6] (size 3)
  excluded node 2 blocked by [1]
  excluded node 3 blocked by [4, 6]
  excluded node 5 blocked by [1, 6]
```

Node `4` has degree `1`, so reduction locks in `4` and removes `3`. The remaining graph reduces to `[1, 4, 6]`, matching the optimal size of `3`.

## Code

**Fast input scanner.** Reads stdin in large chunks and parses non-negative integers without allocating token strings.

```cpp
static inline int nextInt() {
  while (inputPos < inputLen) {
    unsigned char ch = static_cast<unsigned char>(inputBuffer[inputPos]);
    if (ch >= '0' && ch <= '9') {
      break;
    }
    ++inputPos;
  }
  int value = 0;
  while (inputPos < inputLen) {
    unsigned char ch = static_cast<unsigned char>(inputBuffer[inputPos]);
    if (ch < '0' || ch > '9') {
      break;
    }
    value = value * 10 + (ch - '0');
    ++inputPos;
  }
  return value;
}
```

The scanner skips spaces, tabs, blank lines, and carriage returns. It stops safely at `inputLen` even when the final line lacks a trailing newline.

**Exact unconfined vertex check.** Expands a forced set `setS` inside the neighborhood `nbrS` to find nodes that cannot sit in every maximum set.

```cpp
static int reduceUnconfined() {
  int64_t workUsed = 0;
  int removedCount = 0;
  BitSet setS;
  BitSet nbrS;
  for (int startNode = 0; startNode < nodeCount && workUsed < maxUnconfWork; ++startNode) {
    if (vertexState[startNode] != stateUndecided) {
      continue;
    }
    setS.clear(wordCount);
    setS.set(startNode);
    for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
      nbrS.words[wordIdx] = adjBits[startNode].words[wordIdx];
    }
    bool unconfined = false;
    for (int step = 0; step < 16 && workUsed < maxUnconfWork; ++step) {
      int bestOutCount = maxNodes;
      int bestExtension = -1;
      for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
```

The loop runs at most `16` expansion steps per node under `maxUnconfWork`. A candidate with one hit in `setS` and zero outside neighbors proves `startNode` is unconfined.

**Component dispatch and exact solvers.** Splits undecided nodes into connected components and tries exact solvers before local search.

```cpp
    if (compSize <= 75 || (compSize <= 450 && density >= 0.65)) {
      if (tryExactComplementClique(compNodes, seedNodes)) {
        for (int nodeId : seedNodes) {
          finalInSet[nodeId] = 1;
        }
        continue;
      }
    }
    remainingNodes += compSize;
```

Bipartite components already finish inside `solveBipartiteComponent` via Hopcroft-Karp matching. Small components (`compSize <= 75`) and dense ones (`density >= 0.65`) run `tryExactComplementClique` with a capped node budget.

**Bitset `(1, 2)`-swap search.** Finds two non-adjacent 1-tight neighbors of `owner` using 64-bit word masks instead of nested pair loops.

```cpp
  BitSet candBits;
  auto localSearch12 = [&]() {
    while (dirtyTop > 0 && workUsed < workCap) {
      fillFree();
      int owner = dirtyStack[--dirtyTop];
      inDirty[owner] = 0;
      if (!inSet[owner]) {
        continue;
      }
      int candCount = 0;
      int startPos = localHead[owner];
      int endPos = localHead[owner + 1];
      workUsed += 6 + (endPos - startPos);
      for (int pos = startPos; pos < endPos; ++pos) {
        int neighbor = localNbr[pos];
        if (!inSet[neighbor] && tightness[neighbor] == 1) {
          candList[candCount++] = neighbor;
        }
      }
      if (candCount < 2) {
        continue;
      }
      candBits.clear(localWords);
      for (int idx = 0; idx < candCount; ++idx) {
        candBits.set(candList[idx]);
      }
```

The expression `candBits.words[wordIdx] & ~localAdj[nodeA].words[wordIdx]` locates a valid partner in one bit scan. Clearing `bitA` avoids pairing `nodeA` with itself.

**Configuration-checked plateau move.** Picks the oldest eligible 1-tight candidate from `confOneList` using sampled selection.

```cpp
    if (poolSize > 0) {
      int tries = (poolSize < bmsSampleCount) ? poolSize : bmsSampleCount;
      int bestAge = iterCount + 1;
      for (int t = 0; t < tries; ++t) {
        int candidate = pool[randIndex(rngState, poolSize)];
        workUsed += 4;
        if (lastMoveAge[candidate] < bestAge) {
          bestAge = lastMoveAge[candidate];
          pick = candidate;
        }
      }
    }
    if (pick >= 0) {
      int owner = tightXor[pick];
      lastMoveAge[owner] = iterCount;
      lastMoveAge[pick] = iterCount;
      removeFromSet(owner);
      addToSet(pick);
      fillFree();
```

`randIndex` uses a 32-bit multiply-shift instead of modulo division. When `confOneCount` is zero, the pool falls back to `oneList` so the walk never stalls.

## Complexity

The phase costs for a graph with `n` nodes, `m` edges, and `W = ceil(n / 64)` bitset words:

| Phase | Time | Space |
|---|---|---|
| Bulk input and graph build | `O(input + m)` | `O(input + n * W + m)` |
| Low-degree folds and twins | `O(n * W + m)` | `O(n * W)` |
| Domination and unconfined caps | `O(maxDomWork + maxUnconfWork)` | `O(n * W)` |
| Bipartite matching components | `O(m * sqrt(n))` | `O(n + m)` |
| Complement clique branch-and-bound | `O(maxBbmcNodes * W)` | `O(n * W)` |
| Plateau, `(1, 2)`-swap, and kicks | `O(totalSearchBudget)` | `O(n * W + m)` |
| Unwind, maximality sweep, and output | `O(n + m)` | `O(flushBlockBytes)` |

All phases operate on flat arrays and stay bounded inside the judge limits.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(input + m * sqrt(n) + maxBbmcNodes * W + totalSearchBudget)` |
| Space | `O(input + n * W + m)` |

An unreduced exact search takes `O(2^n)` worst-case time and fails on large sparse graphs. Exact shrinking plus exact easy components and capped configuration-checked local search handles `2000` nodes and `40000` edges well inside the limit.
