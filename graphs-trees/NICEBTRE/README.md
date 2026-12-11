# NICEBTRE - Nice Binary Trees (SPOJ)

<https://www.spoj.com/problems/NICEBTRE/>

## Problem

A nice binary tree is a rooted binary tree where every node is a leaf or has exactly two children. Its preorder traversal writes `l` for leaves and `n` for other nodes. Given T such strings, print the depth of each tree (the longest path from the root, counted in edges).

| item | bound |
|---|---|
| test cases T | 0 < T < 20 |
| string length | at most 10000 |
| judge limit | 1 s, 1536 MB |

Sample:

```
3
l
nlnll
nlnnlll
```

Output:

```
0
2
3
```

## Idea

Scan the preorder string once with a stack of open internal nodes, each remembering how many children it still expects. The depth of the node being read is the current stack size, so track its maximum. A leaf completes a child slot, and any node that gets both children pops, which may complete its own parent in turn.

## Why It Works

1. Preorder visits a node before its children, so when a node is read, the stack holds exactly its ancestors.
2. An `n` opens a node with two pending children; an `l` has none.
3. After a node is complete, exactly one child slot of its parent is filled, and a parent with no slots left is complete too, which the pop loop propagates.
4. The largest stack size seen is the largest number of ancestors, which is the depth.

| term | meaning |
|---|---|
| `pending` | remaining children of every open internal node |
| `best` | deepest level reached |

## Code

```cpp
        for (const char *p = text; *p != '\0'; ++p) {
            if (static_cast<int>(pending.size()) > best) {
                best = static_cast<int>(pending.size());
            }
            if (*p == 'n') {
                pending.push_back(2);
            } else {
```

```cpp
                while (!pending.empty()) {
                    --pending.back();
                    if (pending.back() > 0) {
                        break;
                    }
                    pending.pop_back();
                }
```

## Complexity

| phase | time | space |
|---|---|---|
| one tree | O(length) | O(depth) |
