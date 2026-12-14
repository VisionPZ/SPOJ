# LASTSHOT - Last Shot (SPOJ)

<https://www.spoj.com/problems/LASTSHOT/>

## Problem

Bombs are nodes. "B is in range of A" is a directed edge A -> B: triggering A explodes A and every bomb reachable from A. Find the maximum impact over all choices of the one bomb to trigger.

| item | bound |
|---|---|
| bombs N | 1 to 10000 |
| relations M | 1 to 10000 |

Sample:

```
4 3
1 2
2 4
1 3
```

Output:

```
4
```

## Idea

The impact of a bomb is the size of its reachable set. Collapse strongly connected components with Kosaraju; inside one SCC every bomb reaches every other, so the component is atomic and its members are counted once. The condensation is a DAG, and a bitset per component holds its reachable nodes: process components in reverse topological order and OR in each successor's bitset. The answer is the largest bit count.

## Why It Works

1. Explosions only follow edges, so exactly the reachable set of the triggered bomb explodes.
2. Every node of an SCC reaches every other, so any trigger in it explodes the whole SCC; no outside node is reachable from a member of the SCC that is not reachable from the SCC itself.
3. In the condensation DAG, `reach(c)` is the members of `c` plus the union of `reach(d)` over successors `d`; reverse topological order computes every successor first.
4. The maximum popcount over components is therefore the maximum impact over bombs.

| term | meaning |
|---|---|
| `comp` | SCC id of each bomb |
| `dag` | condensation adjacency |
| `reach[c]` | bitset of bombs reachable from SCC c |

## Code

```cpp
  int words = (n + 63) / 64;
  std::vector<std::vector<uint64_t>> reach(
      static_cast<size_t>(compCount),
      std::vector<uint64_t>(static_cast<size_t>(words), 0));
```

```cpp
    for (int succ : dag[static_cast<size_t>(c)]) {
      for (int w = 0; w < words; w++) {
        reach[static_cast<size_t>(c)][static_cast<size_t>(w)] |=
            reach[static_cast<size_t>(succ)][static_cast<size_t>(w)];
      }
    }
```

```cpp
    int count = 0;
    for (uint64_t word : reach[static_cast<size_t>(c)]) {
      count += __builtin_popcountll(word);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| Kosaraju SCC | O(N + M) | O(N + M) |
| bitset closure | O((N + M) * N / 64) | O(N * N / 64) |

| measure | Big O |
|---|---|
| time | O((N + M) * N / 64) |
| space | O(N * N / 64 + N + M) |
