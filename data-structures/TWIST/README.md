# TWIST - Twist (SPOJ)

<https://www.spoj.com/problems/TWIST/>

## Problem

There are N thimbles in a row, holding the numbers 1 to N from left to right. Each of M operations reverses a contiguous block of positions [P, Q]. Print the final order of the numbers.

| item | bound |
|---|---|
| N | 1 to 100000 |
| M | 1 to 100000 |
| P, Q | 1 <= P <= Q <= N |

Sample:

```
5 2
1 3
4 5
```

Output:

```
3 2 1 5 4
```

## Idea

Keep the sequence in an implicit treap: a randomized binary search tree whose in-order traversal is the current sequence. Each node stores its subtree size, so the node at position k is found by comparing k with the size of the left subtree.

A reversal of [P, Q] is three splits and two merges: split off the first P-1 elements, split off the Q-P+1 elements of the block, flip a lazy flag on the block, then merge everything back. The lazy flag swaps the block's left and right children and is pushed down before any descent.

## Why It Works

1. The treap holds the sequence in in-order, and the size field makes position-based splits exact: splitting after k elements yields the first k elements and the rest.
2. Reversing a sequence equals swapping its two halves recursively, which is exactly what swapping each node's children does to an in-order traversal.
3. Marking the block's root with a flag instead of touching all its nodes keeps one reversal at O(log N); the flag is applied lazily when a later split or merge descends into it.
4. Random priorities keep the tree height O(log N) in expectation, independent of the query pattern, so M reversals cost O((N + M) log N).

| term | meaning |
|---|---|
| `size` | number of nodes in a subtree |
| `reversed` | pending flip for a whole subtree |

## Code

```cpp
void applyReverse(Node* node) {
    if (!node) return;
    node->reversed = !node->reversed;
    std::swap(node->left, node->right);
}
```

```cpp
            split(root, left - 1, prefix, middle);
            split(middle, right - left + 1, middle, suffix);
            applyReverse(middle);
            root = merge(prefix, merge(middle, suffix));
```

## Complexity

| phase | time | space |
|---|---|---|
| build | O(N log N) | O(N) |
| one reversal | O(log N) expected | O(1) extra |
| whole input | O((N + M) log N) expected | O(N) |

| measure | Big O |
|---|---|
| time | O((N + M) log N) expected |
| space | O(N) |
