# POLICEMEN - Police Men (SPOJ)

<https://www.spoj.com/problems/POLICEMEN/>

## Problem

A country is a tree of N cities with the airport in city 1. For each query the thief starts in city `a` and walks the shortest path to city 1, while the policeman starts in city `b` and moves at the same speed. Interception is possible at a city `x` on the thief's path when the policeman arrives no later than the thief (`dist(b, x) <= thief time at x`); arriving earlier means he can wait. For every query print `YES x` with the interception city nearest to the policeman, or `NO`.

| item | bound |
|---|---|
| N cities | 1 to 10000 |
| Q queries | 1 to 10000 |

Sample:

```
5
1 2
1 3
2 4
4 5
4
1 2
1 1
5 4
2 3
```

Output:

```
NO
YES 1
YES 4
YES 1
```

## Idea

Root the tree at the airport, city 1, and let `c = lca(a, b)`. The path from the policeman's city `b` to the root meets the thief's path exactly at `c`, so `c` is the city of the thief's route closest to the policeman. The thief needs `depth[a] - depth[c]` steps to reach `c`, the policeman needs `depth[b] - depth[c]`. The policeman catches the thief at `c` exactly when `depth[b] <= depth[a]`.

## Why It Works

1. Every city on the thief's route from `a` upward is an ancestor of `a`; the nearest one to `b` is the lowest common ancestor `c`.
2. Before `c` on the route, each step toward the airport moves away from `b` by one edge while the thief's time grows by one, so the gap `dist(b, x) - time(x)` never decreases; after `c` the gap stays constant: `dist(b, x) - time(x) = depth[b] - depth[a]`.
3. If `depth[b] <= depth[a]`, the policeman reaches `c` at or before the thief and waits there; since `c` is nearest to him, it is the required city.
4. If `depth[b] > depth[a]`, the gap is positive at `c` and cannot shrink later, so no city on the route can be reached in time.

| term | meaning |
|---|---|
| `depth[v]` | edges from city 1 to `v` |
| `lca(a, b)` | lowest common ancestor of `a` and `b` |
| `up[k][v]` | `2^k`-th ancestor of `v` |

## Code

Rooting and ancestor table:

```cpp
    for (int idx = 0; idx < static_cast<int>(order.size()); ++idx) {
        int u = order[idx];
        for (int v : adj[u]) {
            if (seen[v]) continue;
            seen[v] = 1;
            depth[v] = depth[u] + 1;
            up[0][v] = u;
            order.push_back(v);
        }
    }
    for (int k = 1; k < log; ++k)
        for (int v = 1; v <= n; ++v)
            up[k][v] = up[k - 1][up[k - 1][v]];
```

Per query, the depth test decides the verdict and the LCA gives the city:

```cpp
        if (depth[b] > depth[a]) {
            printf("NO\n");
            continue;
        }
```

```cpp
            for (int k = log - 1; k >= 0; --k)
                if (up[k][x] != up[k][y]) {
                    x = up[k][x];
                    y = up[k][y];
                }
            x = up[0][x];
```

## Complexity

| phase | time | space |
|---|---|---|
| rooting and lifting table | O(N log N) | O(N log N) |
| all queries | O(Q log N) | O(1) |

| measure | Big O |
|---|---|
| time | O(N log N + Q log N) |
| space | O(N log N) |
