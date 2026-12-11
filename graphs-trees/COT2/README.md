# COT2 — Count on a tree II (SPOJ)

<https://www.spoj.com/problems/COT2/>

## Problem

A weighted tree of N nodes (N up to 40000) answers M queries (M up to 100000): how many distinct weights lie on the path from u to v.

| item | bound |
|---|---|
| nodes N | up to 40000 |
| queries M | up to 100000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
8 2
105 2 9 3 8 5 7 7
1 2
1 3
1 4
3 5
3 6
3 7
4 8
2 5
7 8
```

Output:

```
4
4
```

## Idea

Mo's algorithm on a tree. Build the Euler tour with each node appearing at entry and exit. A path query becomes an interval: if u is an ancestor of v, `[first[u], first[v]]`; otherwise `[second[u], first[v]]` plus the lowest common ancestor. Within the interval a node appears twice when it is outside the path and once when inside, so toggling presence while moving the window maintains exactly the path's multiset. Sort queries by block of the left end and alternate the right end, and keep a frequency table to track the distinct count.

## Why It Works

1. In the Euler tour, entries and exits alternate, so between `second[u]` and `first[v]` every path node appears once and every other node zero or two times.
2. Toggling a node on each occurrence therefore keeps exactly the nodes of the current path present.
3. The lowest common ancestor is outside the interval in the non-ancestor case and is added separately.
4. Mo ordering bounds the total movement to O((N + M) sqrt N), and the frequency table gives the distinct count in O(1) per toggle.

| term | meaning |
|---|---|
| `euler` | tour of length 2N |
| `firstPosition`, `secondPosition` | entry and exit indices |
| `up` | binary lifting table for the LCA |
| `present`, `frequency`, `distinct` | current window state |

## Code

**Path to interval.** The ancestor case uses the entry positions; otherwise the exit of u.

```cpp
    if (firstPosition[first] > firstPosition[second]) std::swap(first, second);
    const int ancestor = lowestCommonAncestor(first, second);
    Query &query = queries[index];
    query.index = index;
    if (ancestor == first) {
      query.left = firstPosition[first];
      query.right = firstPosition[second];
      query.extra = -1;
    } else {
      query.left = secondPosition[first];
      query.right = firstPosition[second];
      query.extra = ancestor;
    }
```

**Toggling a node.** Presence flips and the distinct count follows the frequency table.

```cpp
    while (currentRight < query.right) {
      const int node = euler[++currentRight];
      if (present[node]) {
        if (--frequency[weight[node]] == 0) distinct--;
        present[node] = 0;
      } else {
        if (frequency[weight[node]]++ == 0) distinct++;
        present[node] = 1;
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| preprocessing | O(N log N) | O(N log N) |
| Mo's algorithm | O((N + M) sqrt N) | O(N + M) |

| measure | Big O |
|---|---|
| time | O((N + M) sqrt N) |
| space | O(N log N + M) |
