# QMAX3VN - Max Value (SPOJ)

<https://www.spoj.com/problems/QMAX3VN/>

## Problem

A line of soldiers starts empty and receives n events. Event `A x y` inserts a soldier of height x at position y, between the current positions y-1 and y. Event `Q x y` asks for the maximum height among the soldiers standing at positions x through y. Every query answer is printed on its own line.

| item | bound |
|---|---|
| n (events) | 1 to 100000 |
| height x | -10^9 to 10^9 |
| insert position y | 1 to k+1, k soldiers in line |
| query range x..y | 1 <= x <= y <= k |

Sample:

```
10
A 1 1
A 2 2
Q 1 2
A 3 1
A 4 3
Q 2 4
A 5 2
Q 2 3
A 6 3
Q 1 4
```

Output:

```
2
4
5
6
```

## Idea

The line is stored in an implicit treap: a binary search tree keyed by position, where the in-order traversal is exactly the current line, so no key is stored at all and a node's rank is the size of its left subtree plus one. Each node keeps its height, the maximum height of its subtree and the subtree size, and a random priority makes the tree balanced in expectation.

An insertion of a soldier at position y splits the treap into the first y-1 soldiers and the rest, merges the new node between them and merges the two results. A query splits off the first y soldiers, splits that prefix into the first x-1 soldiers and the requested range, reads the maximum stored at the root of the middle part, and merges everything back in order.

## Why It Works

1. Split and merge only rearrange subtrees while preserving in-order order, so the in-order traversal stays the line and a treap split at rank r gives exactly the first r soldiers.
2. The size field is maintained as `1 + left.size + right.size`, so split can route by rank: when the left subtree holds at least the requested count the split point lies there, otherwise the left subtree and the node are skipped.
3. The best field is `max(value, left.best, right.best)` with a sentinel for empty subtrees, so the root of any subtree stores the maximum of exactly its elements.
4. After `split(root, y, ...)` and `split(left, x-1, ...)` the middle treap contains exactly positions x through y, so its root best is the answer.
5. Priorities are independent of the input, so the treap has expected logarithmic height and each operation walks one root-to-leaf path.
6. The empty-subtree sentinel is `INT_MIN`, below every legal height (-10^9 is the minimum), so an absent child can never win a maximum.
7. Merging the three parts back restores the same line for the next event.

| term | meaning |
|---|---|
| `nodes[node].size` | soldiers in the subtree |
| `nodes[node].best` | maximum height in the subtree |
| `nodes[node].priority` | random heap key, independent of positions |

## Code

```cpp
void update(int node) {
    nodes[node].size = 1 + size_of(nodes[node].left) + size_of(nodes[node].right);
    nodes[node].best = std::max(nodes[node].value,
                                std::max(best_of(nodes[node].left), best_of(nodes[node].right)));
}
```

```cpp
void split(int node, int count, int &left_part, int &right_part) {
    if (node == 0) {
        left_part = 0;
        right_part = 0;
        return;
    }
    if (size_of(nodes[node].left) >= count) {
        split(nodes[node].left, count, left_part, nodes[node].left);
        right_part = node;
        update(right_part);
    } else {
        split(nodes[node].right, count - size_of(nodes[node].left) - 1, nodes[node].right,
              right_part);
        left_part = node;
        update(left_part);
    }
}
```

```cpp
            split(root, y, left_part, right_part);
            split(left_part, x - 1, left_part, middle);
            std::printf("%d\n", best_of(middle));
            root = merge(merge(left_part, middle), right_part);
```

## Complexity

| phase | time | space |
|---|---|---|
| each A or Q | O(log n) expected | O(1) extra |
| whole input | O(n log n) expected | O(n) |

| measure | Big O |
|---|---|
| time | O(n log n) expected |
| space | O(n) |
