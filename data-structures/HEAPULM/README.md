# HEAPULM - Binary Search Heap Construction (SPOJ)

<https://www.spoj.com/problems/HEAPULM/>

## Problem

Given up to 50000 nodes, each carrying a unique lower-case label and a unique priority, build the treap that is both a binary search tree on the labels and a heap on the priorities (the root holds the greatest priority), then print it as nested parentheses `(<left><label>/<priority><right>)`, omitting empty subtrees. A file holds several test cases and ends with a lone `0`.

| item | bound |
|---|---|
| nodes per case | 1 to 50000 |
| test cases | until the terminating 0 |
| priority | non-negative integer, 64-bit safe |
| label | non-empty lower-case string |
| judge limit | 1000 ms, 1536 MB, 50000 B source |

Sample:

```
7 a/7 b/6 c/5 d/4 e/3 f/2 g/1
7 a/1 b/2 c/3 d/4 e/5 f/6 g/7
7 a/3 b/6 c/4 d/7 e/2 f/5 g/1
0
```

Output:

```
(a/7(b/6(c/5(d/4(e/3(f/2(g/1)))))))
(((((((a/1)b/2)c/3)d/4)e/5)f/6)g/7)
(((a/3)b/6(c/4))d/7((e/2)f/5(g/1)))
```

## Idea

Sorting the pairs by label gives the BST in-order sequence, and the treap is exactly the Cartesian tree of that sequence keyed by priority: each node's parent is the nearest node with a greater priority. A stack holding the right spine, with decreasing priorities from bottom to top, builds that tree in one pass. The print walks the tree with an explicit task stack so a 50000-deep chain cannot overflow the call stack.

## Why It Works

1. In-order traversal of a BST visits labels in sorted order, so every treap on this node set has the label-sorted sequence as its in-order walk.
2. The Cartesian tree of a sequence is the unique binary tree that is a BST on the sequence order and a heap on the keys; here that is the unique treap.
3. The spine stack holds the path from the root along right children, so its priorities decrease from bottom to top.
4. A new node pops every spine node with a smaller priority; the last popped one is the root of the popped block and becomes the new node's left subtree, while the new node becomes the right child of the remaining top.
5. Each node enters and leaves the spine once, so after the sort the build is linear.
6. A sorted-priority input produces a chain of depth 50000, so both the build and the print avoid recursion.

| term | meaning |
|---|---|
| `order` | node indices sorted by label |
| `spine` | right spine of the treap, priorities decreasing |
| `leftChild` / `rightChild` | children of each node, `-1` for none |
| `pending` | print tasks: node plus stage |

## Code

**Cartesian build over the label-sorted order.** The popped block hangs as the left subtree, the survivor adopts the new node on its right.

```cpp
    for (int position = 0; position < nodeCount; position++) {
      int current = order[position];
      int last = -1;
      while (!spine.empty() && priority[spine.back()] < priority[current]) {
        last = spine.back();
        spine.pop_back();
      }
      leftChild[current] = last;
      if (!spine.empty()) rightChild[spine.back()] = current;
      spine.push_back(current);
    }
```

**Iterative print.** Stage 0 emits `(`, stage 1 emits `label/priority`, stage 2 emits `)`.

```cpp
      if (task.second == 0) {
        out += '(';
        pending.push_back({node, 1});
        pending.push_back({leftChild[node], 0});
      } else if (task.second == 1) {
        out += label[node];
        out += '/';
        out += std::to_string(priority[node]);
        pending.push_back({node, 2});
        pending.push_back({rightChild[node], 0});
      } else {
        out += ')';
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| sort by label | O(n log n) | O(n) |
| build and print | O(n) | O(n) |
| one test case | O(n log n) | O(n) |

| measure | Big O |
|---|---|
| time | O(n log n) |
| space | O(n) |

The comparison sort dominates; the stack passes are linear because every node is pushed and popped once in each of them.
