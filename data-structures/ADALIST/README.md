# ADALIST - Ada and List (SPOJ)

<https://www.spoj.com/problems/ADALIST/>

## Problem

A TODO-list holds numbers. Queries insert a number at position k, erase the number at position k, or print the number at position k. Positions are 1-based and refer to the list state at that moment.

| item | bound |
|---|---|
| initial elements N | 1 to 100000 |
| queries Q | below 500000 |
| values | 0 to 10^9 |
| insert position | 1 to current size + 1 |
| erase and print position | 1 to current size |

Sample:

```
6 10
1 2 4 8 16 32
3 4
1 1 7
3 2
2 2
2 2
3 2
1 6 666
3 6
2 1
3 1
```

Output:

```
8
1
4
666
4
```

## Idea

The list is stored in an implicit treap: a binary search tree whose only key is the position, kept balanced by random priorities. Each node records the size of its subtree, so the element at rank k is found by comparing k with the left subtree size. An insertion splits the treap after k-1 elements and merges the new node back in; an erase splits out one element; a print descends to the k-th node.

## Why It Works

1. The in-order traversal of the treap is exactly the current list, so ranks match positions.
2. For a node with left subtree size L, ranks 1..L lie left, rank L+1 is the node, ranks above L+1 lie right; subtracting L+1 moves the search right.
3. `split(t, k)` returns the first k elements and the rest, preserving in-order sequence, so inserting between the two parts places x at position k.
4. Erasing is the same split with k-1 then one element, and merging the outer parts closes the gap.
5. Random priorities give expected logarithmic depth, so every operation touches O(log n) nodes.

| term | meaning |
|---|---|
| `subtreeSize[t]` | number of elements in the subtree rooted at t |
| `nodePriority[t]` | random heap key balancing the treap |
| `split(t, k, a, b)` | a gets first k elements of t, b gets the rest |

## Code

```cpp
    if (subtreeSize[leftChild[t]] >= k) {
        split(leftChild[t], k, a, leftChild[t]);
        b = t;
    } else {
        split(rightChild[t], k - subtreeSize[leftChild[t]] - 1, rightChild[t], b);
        a = t;
    }
```

```cpp
                split(root, k - 1, first, second);
                root = merge(merge(first, newNode(x)), second);
```

## Complexity

| phase | time | space |
|---|---|---|
| build | O(N log N) expected | O(N) |
| insert | O(log n) expected | O(1) |
| erase | O(log n) expected | O(1) |
| print | O(log n) expected | O(1) |
| whole input | O((N + Q) log(N + Q)) expected | O(N + Q) |
