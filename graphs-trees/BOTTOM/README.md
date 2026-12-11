# BOTTOM - The Bottom of a Graph (SPOJ)

<https://www.spoj.com/problems/BOTTOM/>

## Problem

Several directed graphs follow each other in one input, each given as `v e` followed by `e` vertex pairs, and the list ends with a lone `0`. For every graph, print in increasing order each vertex `v` such that every vertex reachable from `v` can reach `v` back; print an empty line when the bottom is empty.

| item | bound |
|---|---|
| vertices v | 1 to 5000 |
| edges e | non-negative, no upper bound stated |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3 3
1 3 2 3 3 1
2 1
1 2
0
```

Output:

```
1 3
2
```

## Idea

Collapse the graph into strongly connected components. A vertex is in the bottom exactly when its component is a sink of the condensation, meaning it has no edge leaving to another component. The solution runs Kosaraju twice with explicit stacks, marks components that own an inter-component edge, and prints every vertex whose component is unmarked.

## Why It Works

1. Inside one SCC every vertex reaches every other vertex, so the sink property is constant on a component.
2. If a component has an edge to a different component, its vertices reach a vertex outside, and the condensation is acyclic, so that outside vertex can never reach back.
3. If a component has no outgoing edge, every vertex reachable from it stays inside it, hence reaches every vertex of it.
4. Scanning vertices `1..v` in order prints the answer already sorted, and a self-loop or duplicated edge never leaves its own component.

## Code

First pass, the finishing order with an explicit stack:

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

Output, vertices of components without an outgoing edge:

```cpp
    bool first = true;
    for (int node = 1; node <= vertexCount; node++) {
      if (hasOutgoing[component[node]]) continue;
      if (!first) std::printf(" ");
      std::printf("%d", node);
      first = false;
    }
    std::printf("\n");
```

## Complexity

| phase | time | space |
|---|---|---|
| Kosaraju | O(V + E) | O(V + E) |
| output | O(V) | O(V) |

| measure | Big O |
|---|---|
| time | O(V + E) per graph |
| space | O(V + E) per graph |
