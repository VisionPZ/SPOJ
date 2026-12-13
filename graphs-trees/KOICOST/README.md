# KOICOST - Cost (SPOJ)

<https://www.spoj.com/problems/KOICOST/>

## Problem

An undirected graph has N vertices and M edges with pairwise distinct weights. For every pair u < v, Cost(u, v) repeatedly deletes the globally lightest edge while u and v remain connected, and sums the deleted weights. Output the sum of Cost(u, v) over all pairs, modulo 10^9.

| item | bound |
|---|---|
| vertices N | 1 to 100000 |
| edges M | 0 to 100000 |
| weight w | 1 to 100000, all distinct |
| answer modulus | 10^9 |

Sample input:

```
6 7
1 2 10
2 3 2
4 3 5
6 3 15
3 5 4
4 5 3
2 6 6
```

Sample output:

```
256
```

## Idea

Let B(u, v) be the maximin bottleneck: the largest weight w such that u and v stay connected using only edges of weight at least w. The deletion process removes every edge of weight below B(u, v) while the pair is still connected, then the edge of weight exactly B(u, v) separates them. So Cost(u, v) is the sum of all edge weights up to B(u, v).

Sort the edges ascending and store prefix sums P(w) of all weights up to each edge. Then build a maximum spanning forest with a disjoint-set union processing edges descending: a union of components with sizes a and b assigns bottleneck w to exactly a*b pairs, contributing a*b*P(w). Disconnected pairs are never merged and contribute nothing, which matches a Cost of zero.

## Why It Works

1. Every edge lighter than B(u, v) is deleted before the pair can separate, and the pair is still connected at that point because the maximin path uses only edges of weight at least B(u, v).
2. The edge of weight B(u, v) lies on every path achieving the bottleneck, and no path with all edges heavier exists, so deleting it is exactly what separates the pair.
3. Thus Cost(u, v) = P(B(u, v)), a value that depends only on the bottleneck.
4. Kruskal descending merges components precisely when an edge is the bottleneck of the pairs it joins, so each merge contributes its pair count times the prefix sum at that weight.
5. Summing over merges counts every connected pair once and every disconnected pair zero times.

| term | meaning |
|---|---|
| `B(u, v)` | maximin bottleneck between u and v |
| `prefix[index]` | sum of all weights up to the sorted edge at index, modulo 10^9 |
| `pairs` | product of merged component sizes, the count of pairs with that bottleneck |

## Code

**Prefix sums.** The ascending sort turns the weight prefix into one running total per edge.

```cpp
    running = (running + edges[index].weight) % MODULUS;
    prefix[index] = running;
```

**Descending union.** Each successful merge adds the pair count times the prefix at that edge.

```cpp
  for (int index = edgeCount - 1; index >= 0; index--) {
    long long pairs = components.unite(edges[index].first, edges[index].second);
    answer = (answer + pairs % MODULUS * prefix[index]) % MODULUS;
  }
```

**Union by size.** The component sizes give the pair count before they are merged.

```cpp
    long long pairs = static_cast<long long>(size_[firstRoot]) * size_[secondRoot];
    parent_[secondRoot] = firstRoot;
    size_[firstRoot] += size_[secondRoot];
    return pairs;
```

## Complexity

| phase | time | space |
|---|---|---|
| edge sort | O(M log M) | O(M) |
| prefix sums | O(M) | O(M) |
| descending unions | O(M alpha(N)) | O(N) |
| total | O(M log M) | O(N + M) |
