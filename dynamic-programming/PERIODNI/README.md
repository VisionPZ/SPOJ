# PERIODNI - Periodic table (SPOJ)

<https://www.spoj.com/problems/PERIODNI/>

## Problem

A histogram of N columns (aligned at the bottom, heights up to 1000000) must hold K noble gases so that no two squares are close: two squares are close when they share a column, or share a row with every square between them present. Count the placements modulo 1000000007.

| item | bound |
|---|---|
| N | 1 to 500 |
| K | 1 to 500 |
| column height | 1 to 1000000 |

Sample:

```
5 2
2 3 1 2 4
```

Output:

```
43
```

## Idea

Split the histogram into the maximal rectangles of its Cartesian tree (min-heap). A node with interval width `w`, height `h` and parent height `p` owns the `h - p` rows above the parent, so its rectangle is `w` columns by `h - p` rows. Place the gases as non-attacking rooks: `dp[node][j]` is the number of ways to put `j` rooks in the subtree, all in distinct columns. Merging children convolves their counts, then `t` extra rooks go into the node rectangle by choosing `t` of the `w - j` free columns, `t` of the `h - p` rows, and matching them: `C(w-j,t) * C(h-p,t) * t!`.

## Why It Works

1. Two squares in one column always have a solid path between them, so every valid placement uses distinct columns.
2. At one row, the squares between two cells exist exactly when both lie in the same maximal block, and each block at each row belongs to exactly one Cartesian-tree rectangle; hence at most one rook per row inside a rectangle is exactly the closeness rule.
3. Row bands of nested rectangles are disjoint, and two rectangles of different nodes sharing a row are separated by a column shorter than that row, so cross-rectangle cells are never close.
4. A child subtree already uses `j` distinct columns inside the node width `w`, so `C(w-j,t)` keeps the column constraint global.
5. Rows and columns are chosen independently and matched by `t!`, which counts every injective assignment once.

## Code

```cpp
  for (int i = 0; i < n; ++i) {
    int last = -1;
    while (!stack.empty() && height[stack.back()] > height[i]) {
      last = stack.back();
      stack.pop_back();
    }
    if (!stack.empty()) {
      rightChild[stack.back()] = i;
      parent[i] = stack.back();
    }
    if (last != -1) {
      leftChild[i] = last;
      parent[last] = i;
    }
    stack.push_back(i);
  }
```

```cpp
      int maxT = std::min(std::min(extra, w - j), k - j);
      for (int t = 0; t <= maxT; ++t) {
        long long ways = merged[j] * chooseSmall(w - j, t) % MOD;
        ways = ways * waysExtra[t] % MOD * fact[t] % MOD;
        current[j + t] = (current[j + t] + ways) % MOD;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| Cartesian tree | O(N) | O(N) |
| tree knapsack | O(N^2) | O(NK) |
| rectangle placement | O(K * sum min(extra, width)) | O(NK) |

| measure | Big O |
|---|---|
| time | O(N^2 K) worst case |
| space | O(NK) |
