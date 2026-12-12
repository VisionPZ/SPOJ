# ULM09 - Road lighting (SPOJ)

<https://www.spoj.com/problems/ULM09/>

## Problem

Byteland has `m` junctions and `n` bidirectional roads, each `z` meters long. After switching some roads off, every junction must still reach every other junction through illuminated roads. Maximize the total length of the roads switched off.

| item | bound |
|---|---|
| junctions `m` | 1 to 200000 |
| roads `n` | m-1 to 200000 |
| total road length | below 2^31 |

Sample input:

```
7 11
0 1 7
0 3 5
1 2 8
1 3 9
1 4 7
2 4 5
3 4 15
3 5 6
4 5 8
4 6 9
5 6 11
0 0
```

Output:

```
51
```

## Idea

Keep a minimum spanning tree illuminated. It connects every junction and has the smallest possible total length, so the saving `total length - MST weight` is maximal. Kruskal builds the MST: sort the roads by length, unite endpoints with a disjoint set, and stop after `m-1` unions.

## Why It Works

1. The illuminated roads must connect the graph, so they contain a spanning tree and their length is at least the MST weight.
2. An MST is connected, so it is itself a valid lighting with exactly the MST weight.
3. Therefore the maximum saving is the total length minus the MST weight.
4. Kruskal returns an MST: the shortest edge crossing any cut is safe, and the disjoint set tracks the components exactly.

## Code

```cpp
        std::sort(edges.begin(), edges.end(), [](const Edge &left, const Edge &right) {
            return left.weight < right.weight;
        });
```

```cpp
        for (const Edge &edge : edges) {
            if (components.unite(edge.from, edge.to)) {
                kept += edge.weight;
                ++used;
                if (used == junctions - 1) {
                    break;
                }
            }
        }
        std::printf("%lld\n", total - kept);
```

## Complexity

| phase | time | space |
|---|---|---|
| sorting the roads | O(n log n) | O(n) |
| Kruskal with disjoint set | O(n alpha(m)) | O(m) |
| one test case | O(n log n) | O(n + m) |
