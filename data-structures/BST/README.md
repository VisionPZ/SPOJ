# BST - Binary Search Tree (SPOJ)

<https://www.spoj.com/problems/BST/>

## Problem

Insert the numbers of a permutation of `1..N` into a binary search tree in the given order, the first number becoming the root. Every comparison made while inserting a number increases a counter, and after each insertion the current counter is printed.

| item | bound |
|---|---|
| N | 1 to 300000 |
| values | each of 1..N exactly once |
| counter | up to N*(N-1)/2, about 4.5 * 10^10 |
| judge limit | 1000 ms, 1536 MB, 50000 B |

Sample:

```
8
3
5
1
6
8
7
2
4
```

Output:

```
0
1
2
4
7
11
13
15
```

## Idea

When a value is inserted, its parent in the tree is either its predecessor or its successor among the values already inserted, whichever was inserted later. A later insertion always sits deeper, so keeping the depth of every value turns the choice into a comparison of two numbers. A `std::set` of inserted values supplies both neighbours through one `lower_bound`, the depth array supplies their depths, and the new depth is one more than the deeper neighbour. Adding that depth to a running `long long` reproduces the counter, because inserting a node at depth `d` performs exactly `d` comparisons.

## Why It Works

1. The search for a value walks from the root to the empty child slot where the value is attached, so the last node on that path is its parent.
2. The predecessor and the successor of the value are both on that path: the predecessor is the last node where the walk turned right, the successor the last node where it turned left.
3. For two adjacent keys of a BST one is an ancestor of the other, so the predecessor and successor have different depths, and the deeper one is the later node on the path, hence the parent.
4. A node at depth `d` has `d` ancestors, and the insertion compares against each ancestor once, so its depth equals its comparison count and the counter is the sum of the depths of all inserted nodes.
5. The set holds each value once, and every insertion and lookup is logarithmic in `N`.

| term | meaning |
|---|---|
| `present` | set of values already in the tree |
| `depth[value]` | depth of an inserted value, root depth 0 |
| `counter` | sum of all inserted depths, the printed value |
| `parent` | deeper of the two neighbours |

## Code

**Parent selection and counter update.** One `lower_bound` finds the successor; the predecessor is one step back.

```cpp
      std::set<int>::iterator it = present.lower_bound(value);
      int parent;
      if (it == present.end()) {
        parent = *std::prev(it);
      } else if (it == present.begin()) {
        parent = *it;
      } else {
        int next = *it;
        int previous = *std::prev(it);
        parent = depth[next] > depth[previous] ? next : previous;
      }
      depth[value] = depth[parent] + 1;
      counter += depth[value];
```

**Buffered output.** Every answer is appended to one string that is written once at the end.

```cpp
    out += std::to_string(counter);
    out += '\n';
```

## Complexity

| phase | time | space |
|---|---|---|
| one insertion | O(log N) | O(1) |
| whole input | O(N log N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N log N) |
| space | O(N) |

A naive insert can degenerate to a chain of depth `N-1` and take `O(N^2)` time; the neighbour rule never walks the tree, so the cost stays `O(N log N)`.
