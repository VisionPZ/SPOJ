# MARYBMW - Mary and BMW (SPOJ)

<https://www.spoj.com/problems/MARYBMW/>

## Problem

An undirected graph has N cities and M roads, each road with a speed limit V. Mary drives from city 1 to city N at a constant speed. Find the maximum constant speed that lets her reach city N, or print -1 when city N is unreachable. Parallel roads between the same pair of cities are allowed.

| item | bound |
|---|---|
| cases T | up to 5 |
| N | 2 to 50000 |
| M | 1 to 100000 |
| V | 1 to 10^18 |

Sample:

```
1
4 5
1 2 80
3 1 20
2 3 60
4 3 300
2 4 90
```

Output:

```
80
```

## Idea

Sort the roads by speed limit descending and feed them to a union-find. The first road whose addition puts city 1 and city N in the same component fixes the answer at that road's speed limit: it is the widest bottleneck path.

## Why It Works

1. Processing roads from the fastest down builds the maximum spanning forest, and the component structure after each step is exactly the set of cities mutually reachable using only roads at least as fast as the current one.
2. The first moment 1 and N share a component, a path between them exists whose every road is at least the current speed, so that speed is achievable.
3. Before that moment no path between 1 and N exists at all in the remaining faster roads, so no larger speed is achievable.
4. If the two cities never join, no path exists and the answer is -1.
5. Every answer is one of the input speed limits, and all comparisons happen on 64-bit integers, so values up to 10^18 are exact.

| term | meaning |
|---|---|
| `speed` | speed limit of one road |
| `answer` | bottleneck of the widest path, or -1 |

## Code

```cpp
    std::sort(edges.begin(), edges.end(),
              [](const Edge &left, const Edge &right) {
                return left.speed > right.speed;
              });
```

```cpp
    Dsu dsu(static_cast<int>(nodeCount));
    long long answer = -1;
    for (const Edge &edge : edges) {
      dsu.unite(edge.first, edge.second);
      if (dsu.find(1) == dsu.find(static_cast<int>(nodeCount))) {
        answer = edge.speed;
        break;
      }
    }
    std::printf("%lld\n", answer);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(M log M) | O(N + M) |

| measure | Big O |
|---|---|
| time | O(M log M) per test case, dominated by sorting |
| space | O(N + M) for the edges and the union-find |
