# LCA - Lowest Common Ancestor (SPOJ)

<https://www.spoj.com/problems/LCA/>

## Problem

For each rooted tree, answer Q queries: the lowest common ancestor of two nodes.
The tree is given as N lines, one per node, each starting with the number of
children followed by their ids. One root, no cycles.

| item | bound |
|---|---|
| nodes N | 1 to 1000 |
| queries Q | 1 to 1000 |
| test cases | first line of the input |

Sample:

```
1
7
3 2 3 4
0
3 5 6 7
0
0
0
0
2
5 7
2 7
```

Output:

```
Case 1:
3
1
```

## Idea

Store each node's parent while reading, find the root as the node with no
parent, and compute depths with one traversal. For a query, lift the deeper
node to the other's depth, then lift both together until they meet.

## Why It Works

1. Equal depth and equal node means the answer is that node.
2. After the first loop both nodes sit at the same depth, and the path from
   each to its ancestor of that depth is unique in a tree.
3. Lifting both by one while they differ keeps them below the LCA, so the
   final parent of either is exactly the first common ancestor.
4. Every node has exactly one parent, so the walk always terminates at the
   root, which is the ancestor of everything.

| term | meaning |
|---|---|
| `parent` | direct parent of each node, 0 for the root |
| `depth` | distance from the root |

## Code

```cpp
        int root = 1;
        while (root <= n && parent[static_cast<size_t>(root)] != 0) {
            ++root;
        }
```

```cpp
            while (v != w) {
                v = parent[static_cast<size_t>(v)];
                w = parent[static_cast<size_t>(w)];
            }
            printf("%d\n", v);
```

## Complexity

| phase | time | space |
|---|---|---|
| build | O(N) | O(N) |
| one query | O(N) worst case | O(1) |

| measure | Big O |
|---|---|
| time | O(N + Q * N) per test case |
| space | O(N) |
