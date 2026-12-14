# DISJPATH - Disjoint Paths (SPOJ)

<https://www.spoj.com/problems/DISJPATH/>

## Problem

An undirected floor plan has N intersections and K students who all walk from intersection 1 to intersection 2. Each student needs a route, and the routes must not cross: no intersection may appear on two routes, except the shared start 1 and the shared class 2. Decide whether K such routes exist and, if they do, print them.

Each case starts with `K N`, followed by N lines, one per intersection, listing its adjacent intersections. A line `0 0` ends the input.

| item | bound |
|---|---|
| K | 1 to 100 |
| N | 2 to 5000 |
| neighbors per intersection | at least 1 |

Sample:

```
3 5
3 4 5
3 4 5
1 2
1 2
1 2
4 5
3 4 5
3 4 5
1 2
1 2
1 2
0 0
```

Output:

```
Case 1:
1 3 2
1 4 2
1 5 2

Case 2:
Impossible
```

## Idea

Give every intersection a capacity of one route and let the two endpoints hold K routes. Split each intersection v into an entry node and an exit node joined by one arc of that capacity, and turn each floor-plan edge into arcs from an exit node to the entry node of its neighbor. Then ask for K units of flow from intersection 1 to intersection 2. If the flow is below K the answer is Impossible; otherwise split the flow into K paths and print each path's intersections.

## Why It Works

1. K routes that only meet at 1 and 2 are exactly K vertex-disjoint paths, so every intermediate intersection lies on at most one route.
2. The entry-to-exit arc of a vertex carries at most one unit, which enforces that limit; intersections 1 and 2 get capacity K because all routes share them.
3. Menger's theorem: the largest number of internally vertex-disjoint 1-2 paths equals the smallest vertex cut between them, and the flow network computes exactly that number.
4. Integral capacities give an integral flow, and any integral flow decomposes into simple 1-2 paths plus cycles, so K units of flow are K routes.
5. When the maximum flow is below K, no K routes exist, and the program prints Impossible.
6. The reconstruction repeatedly walks arcs that still carry flow, subtracts one unit along the found path, and prints the vertices of its exit nodes in order.

| term | meaning |
|---|---|
| `routes` | K, the number of students and routes |
| `nodes` | N, the number of intersections |
| flow unit | one complete route from 1 to 2 |

## Code

Vertex capacity: one route for every intersection except the shared endpoints.

```cpp
    for (int vertex = 0; vertex < nodes; vertex++) {
      int cap = vertex < 2 ? routes : 1;
      network.addArc(2 * vertex, 2 * vertex + 1, cap);
    }
```

Each adjacency entry becomes one directed arc from the exit of the listed intersection to the entry of its neighbor.

```cpp
        long value = std::strtol(cursor, &end, 10);
        if (end == cursor) break;
        cursor = end;
        int neighbor = static_cast<int>(value) - 1;
        if (neighbor >= 0 && neighbor < nodes) {
          network.addArc(2 * vertex + 1, 2 * neighbor, 1);
        }
```

At most K augmenting searches decide feasibility.

```cpp
    while (flow < routes) {
      int pushed = augment(network, source, sink, parent, queue);
      if (pushed == 0) break;
      flow += pushed;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(K (N + E)) | O(N + E) |

| measure | Big O |
|---|---|
| time | K breadth-first searches over the split floor plan |
| space | two nodes and two arcs per intersection, one arc pair per adjacency entry |
