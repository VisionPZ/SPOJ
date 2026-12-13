# UCV2013J - Valences (SPOJ)

<https://www.spoj.com/problems/UCV2013J/>

## Problem

A compound is a complete binary tree dumped in level order as a stream of integers: each test case starts with N (1 ≤ N ≤ 1000000), followed by the N valences Vi (0 ≤ Vi ≤ 100). Print the sum of the valences of the leaves. Input ends with `N = 0`.

| item | bound |
|---|---|
| N | up to 1000000 |
| Vi | 0 to 100 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
6 4 3 2 6 0 3
7 1 1 1 2 1 2 1
0
```

Output:

```
9
6
```

## Idea

Store the tree the way the input does, as a heap: node `i` has children `2i` and `2i+1`. A node is a leaf exactly when `2i > N`, so the leaves are the indices `N/2 + 1` through `N`. Stream the valences, adding each one when its index is in that tail.

## Why It Works

1. Level-order numbering of a complete binary tree is exactly the heap layout, so child indices are `2i` and `2i+1`.
2. A node has no children exactly when `2i > N`, which is independent of how the last level is filled.
3. Every leaf is visited once and every internal node is skipped, so the running total is the leaf sum.
4. Values are consumed in input order, so no tree has to be stored.

| term | meaning |
|---|---|
| `nodeCount` | N, the number of nodes in the heap array |
| `index` | 1-based node position |
| `leafTotal` | running sum of leaf valences |

## Code

```cpp
      if (index * 2 > nodeCount) leafTotal += valence;
```

```cpp
    if (position == length) {
      length = std::fread(buffer, 1, sizeof buffer, stdin);
      position = 0;
      if (length == 0) return -1;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | O(total input) |
| space | O(1), a fixed 64 KiB read buffer |
