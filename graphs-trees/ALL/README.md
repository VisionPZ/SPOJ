# ALL - Installations (SPOJ)

<https://www.spoj.com/problems/ALL/>

## Problem

Two DVDs hold `N1` and `N2` packages. `D` dependences say package `xi` can only be installed after package `yi`. Packages are installed in some topological order; a disc must be inserted to install its packages, and every swap of discs counts as one change, as does the initial insertion and the final removal. Minimize the number of changes.

| item | bound |
|---|---|
| cases | until the `0 0 0` sentinel |
| N1, N2 | 1 to 50000 |
| D | 0 to 100000 |
| time limit | 1 s |

Sample:

```
3 2 1
1 2
2 2 2
1 3
4 2
2 1 1
1 3
0 0 0
```

Output:

```
3
4
3
```

## Idea

A schedule is a sequence of monochromatic blocks of packages, and consecutive blocks alternate between the two DVDs. Give every package a block index: same-color dependences allow equal indices, a dependence across DVDs forces at least one more block. For a fixed first DVD this is a longest path in the dependency DAG with edge weight 1 exactly when the two endpoints sit on different DVDs. The answer is the smallest maximum index over the two possible first DVDs, plus one for the final removal.

## Why It Works

1. Any installation order splits into maximal runs of packages from one DVD, so runs alternate and the number of disc insertions equals the number of runs.
2. Assigning each package its run index gives a monotone labeling: a package never precedes a dependence, and a cross-DVD edge strictly increases the index because colors alternate.
3. Conversely, any labeling with those properties yields a valid order by sorting on the label and, inside a label, on a topological order; all dependences stay satisfied.
4. The smallest feasible label of a package is its base label (1 or 2 depending on the first DVD) raised by every incoming weighted edge, which the DAG longest path computes exactly.
5. Taking the smaller maximum over the two choices of first DVD minimizes the runs, and one extra change removes the last disc.

## Code

```cpp
        while (!pending.empty()) {
            int v = pending.back();
            pending.pop_back();
            order.push_back(v);
            for (int u : adj[v]) {
                if (--indeg[u] == 0) pending.push_back(u);
            }
        }
```

```cpp
        for (int start = 0; start < 2; ++start) {
            std::vector<int> level(n);
            for (int v = 0; v < n; ++v) level[v] = (color[v] == start) ? 1 : 2;
            int highest = 0;
            for (int v : order) {
                if (level[v] > highest) highest = level[v];
                for (int u : adj[v]) {
                    int candidate = level[v] + (color[v] != color[u] ? 1 : 0);
                    if (candidate > level[u]) level[u] = candidate;
                }
            }
            if (highest < best) best = highest;
        }
        printf("%d\n", best + 1);
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(N1 + N2 + D) | O(N1 + N2 + D) |
