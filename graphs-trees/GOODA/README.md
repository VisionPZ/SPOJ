# GOODA - Go on, have fun! (SPOJ)

<https://www.spoj.com/problems/GOODA/>

## Problem

A directed network of N cities joined by M one-way flights. City i holds fun value f_i. The Team walks from city S to city E and collects each city's fun at most once, even when a city is visited several times. Maximize the collected fun.

| item | bound |
|---|---|
| N, M | up to 10^6 |
| f_i | 0 to 10^6 |
| S, E | 1 to N |

Sample:

```
5 6 1 4
5
4
5
10
2
1 2
1 3
2 4
3 4
4 5
5 4
```

Output:

```
22
```

## Idea

Revisiting is free, so every city of a strongly connected component can be collected: once the walk enters an SCC it can tour all of its cities and leave through any city it wants. Condense the SCCs into a DAG whose node weight is the sum of its cities' fun values, then take the maximum-weight path from the component of S to the component of E.

## Why It Works

1. In an SCC, for any entry city u and exit city w there is a walk from u through every city of the component ending at w, so the whole component weight is always collectible.
2. A walk projects onto a walk of the condensation, and every condensation path lifts back to a real walk; the condensation is acyclic, so no component is ever collected twice.
3. Hence the optimum equals the longest weighted path from comp(S) to comp(E).
4. Kosaraju discovers components in topological order, so one sweep over components in increasing id relaxes every condensation edge exactly once.
5. S = E needs no special case: the whole SCC of S is collectible by a closed walk, and the path is a single node.

| term | meaning |
|---|---|
| `component` | SCC id of a city |
| `componentWeight` | sum of fun values inside one SCC |
| `distance` | best fun collectible from comp(S) to a component |

## Code

```cpp
      while (edge != -1 && visited[edgeTo[edge]]) edge = edgeNext[edge];
      currentEdge[u] = edge;
      if (edge == -1) {
        finishOrder[orderLength++] = u;
        top--;
      } else {
```

```cpp
    if (distance[c] < 0) continue;
    for (int edge = componentHead[c]; edge != -1; edge = componentNext[edge]) {
      int d = componentTo[edge];
      long long candidate = distance[c] + componentWeight[d];
      if (candidate > distance[d]) distance[d] = candidate;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| Kosaraju, condensation, DP | O(N + M) | O(N + M) |
