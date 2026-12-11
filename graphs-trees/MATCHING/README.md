# MATCHING - Fast Matching (SPOJ)

<https://www.spoj.com/problems/MATCHING/>

## Problem

N cows (up to 50000), M bulls (up to 50000) and P (up to 150000) possible pairs. Find the maximum number of disjoint cow-bull pairs.

| item | bound |
|---|---|
| N, M | up to 50000 |
| P | up to 150000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
5 4 6
5 2
1 2
4 3
3 1
2 2
4 4
```

Output:

```
3
```

## Idea

Hopcroft-Karp for maximum bipartite matching: alternate breadth-first layering of augmenting paths with depth-first augmentation along the layers, repeating until no augmenting path exists.

## Why It Works

1. A matching is maximum exactly when no augmenting path exists (Berge's theorem).
2. The BFS builds the layer graph of shortest augmenting paths.
3. A DFS along layers finds a maximal set of vertex-disjoint shortest augmenting paths, increasing the matching by their number.
4. Shortest path lengths strictly increase between phases, so there are O(sqrt(V)) phases.

| term | meaning |
|---|---|
| `matchLeft`, `matchRight` | current matching |
| `distance` | BFS layers |
| `augment` | DFS along layers |

## Code

```cpp
static bool augment(int node) {
  for (const int other : adjacency[node]) {
    const int partner = matchRight[other];
    if (partner == 0 || (distance[partner] == distance[node] + 1 && augment(partner))) {
      matchLeft[node] = other;
      matchRight[other] = node;
      return true;
    }
  }
  distance[node] = -1;
  return false;
}
```

## Complexity

| phase | time | space |
|---|---|---|
| whole matching | O(E sqrt(V)) | O(V + E) |

| measure | Big O |
|---|---|
| time | O(E sqrt(V)) |
| space | O(V + E) |
