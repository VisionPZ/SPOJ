# CAPCITY - Capital City (SPOJ)

<https://www.spoj.com/problems/CAPCITY/>

## Problem

Given a directed graph of N cities (up to 100000) and M one-way roads (up to 200000), list every city that is reachable from all other cities.

| item | bound |
|---|---|
| cities N | up to 100000 |
| roads M | up to 200000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
4 4
1 2
3 2
4 3
2 1
```

Output:

```
2
1 2
```

## Idea

Condense the strongly connected components into a DAG. A city is reachable from all others exactly when it lies in the unique sink component (out-degree zero), so if there is not exactly one sink the answer is empty.

## Why It Works

1. Cities in one SCC reach each other, so the property is constant within a component.
2. A sink component is not reachable from anything outside it, so only the unique sink can be the answer; with two sinks neither works.
3. In a DAG every vertex reaches some sink, so when the sink is unique every city reaches it.

Kosaraju twice finds the components: finish order on the graph, then visit in reverse order on the reversed graph.

| term | meaning |
|---|---|
| `order` | finishing order of the first pass |
| `component` | SCC id per city |
| `outDegree` | condensation out-degree |

## Code

```cpp
    while (!stack.empty()) {
      const int node = stack.back();
      if (edgePosition.back() < adjacency[node].size()) {
        const int next = adjacency[node][edgePosition.back()++];
        if (visited[next]) continue;
        visited[next] = 1;
        stack.push_back(next);
        edgePosition.push_back(0);
      } else {
        order.push_back(node);
        stack.pop_back();
        edgePosition.pop_back();
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| Kosaraju | O(N + M) | O(N + M) |
| output | O(N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N + M) |
| space | O(N + M) |
