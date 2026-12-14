# GRAFFDEF - King Graffs Defense (SPOJ)

<https://www.spoj.com/problems/GRAFFDEF/>

## Problem

A connected undirected map of N towns and M roads; two distinct towns are chosen uniformly at random. Output the probability that some single road can be removed to separate them, rounded to 5 decimals.

| item | bound |
|---|---|
| N | 1 to 100000 |
| M | 1 to 500000 |
| time limit | 2 s |
| source limit | 50000 B |

Sample:

```
4 4
1 2
1 3
2 4
4 1
```

Output:

```
0.50000
```

## Idea

Remove every bridge: the graph splits into 2-edge-connected components. A pair of towns is separated by some single road exactly when the two towns lie in different components, so count the pairs inside each component and subtract them from all N(N-1)/2 pairs.

## Why It Works

1. If two towns are in the same 2-edge-connected component, every edge between them lies on a cycle, so deleting any one road leaves a path.
2. If they are in different components, the path between them in the bridge tree crosses at least one bridge, and deleting that bridge separates them.
3. Bridges are found by a DFS low-link pass; the components are then the DSU classes of the non-bridge edges.
4. The probability is `(totalPairs - samePairs) / totalPairs`, all counts exact in 64-bit integers.

| term | meaning |
|---|---|
| `tin` / `low` | DFS entry time and lowest reachable entry time |
| `bridge[e]` | directed edge e is the only link across its cut |
| `samePairs` | pairs that no single road removal can separate |

## Code

Parent edge skip, so the tree edge is not mistaken for a back edge:

```cpp
        if (e == (parentEdge[v] ^ 1)) continue;
```

Bridge marking when a child subtree never reaches above the parent:

```cpp
          if (low[v] > tin[p]) bridge[parentEdge[v]] = 1;
          if (low[v] < low[p]) low[p] = low[v];
```

Final probability:

```cpp
  double answer = static_cast<double>(totalPairs - samePairs) /
                  static_cast<double>(totalPairs);
  std::printf("%.5f\n", answer);
```

## Complexity

| phase | time | space |
|---|---|---|
| bridge DFS | O(N + M) | O(N + M) |
| DSU components | O((N + M) alpha(N)) | O(N) |
| counting pairs | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | O(N + M) |
| space | O(N + M) |
