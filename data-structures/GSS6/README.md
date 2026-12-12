# GSS6 - Can you answer these queries VI (SPOJ)

<https://www.spoj.com/problems/GSS6/>

## Problem

A sequence of N integers receives Q operations:

- `I x y`: insert y at position x (between x - 1 and x).
- `D x`: delete the element at position x.
- `R x y`: replace the element at position x with y.
- `Q x y`: print the maximum non-empty contiguous sum inside A[x..y].

| item | bound |
|---|---|
| initial N | 100000 |
| Q | 100000 |
| element value | 10000 in absolute value |
| time limit | 1 s |
| source limit | 50000 B |
| memory limit | 1536 MB |

Sample:

```
5
3 -4 3 -1 6
10
I 6 2
Q 3 5
R 5 -4
Q 3 5
D 2
Q 1 5
I 2 -10
Q 1 6
R 2 -1
Q 1 6
```

Output:

```
8
3
6
3
5
```

## Idea

Keep the sequence in an implicit treap: a binary search tree keyed by position, where each node stores one element and the size of its subtree, so the k-th element is found by comparing k with the left subtree size. Every node also stores the four max-subarray aggregates of its whole subtree: total sum, best prefix, best suffix and best subarray, all non-empty semantics.

An operation is expressed with two primitives. `splitTree(root, k, a, b)` cuts the first k elements into `a` and the rest into `b`; `mergeTrees(a, b)` glues two trees whose elements are adjacent. Insert, delete, replace and query each become one or two splits, a constant amount of work on the isolated piece, and the merges back. A query reads `bestSubarray` of the middle tree directly.

## Why It Works

1. The treap is a BST on positions and a heap on random priorities, so its expected height is O(log N) and a split or merge touches one root-to-leaf path.
2. Subtree sizes make positions implicit: after `splitTree(t, k, a, b)`, `a` holds exactly the first k elements in order and `b` the remaining ones, regardless of the tree shape.
3. For an adjacent pair of segments, a best subarray either lies entirely in the left, entirely in the right, or crosses the border as a left suffix plus a right prefix; the aggregates in `pull` compute exactly these three candidates.
4. Non-empty semantics use a virtual empty node with sum 0 and prefix, suffix, best all `-INFINITY`, so `max(0, suffix)` and `max(0, prefix)` correctly allow a crossing subarray to drop an empty side, and an all-negative range still answers with its largest single element.
5. The sequence is never empty, so every queried middle tree has at least one element and `bestSubarray` is always a real non-empty answer.

| term | meaning |
|---|---|
| `subtreeSize` | number of elements in the subtree |
| `totalSum` | sum of the subtree |
| `bestPrefix` | largest sum of a non-empty prefix |
| `bestSuffix` | largest sum of a non-empty suffix |
| `bestSubarray` | largest non-empty contiguous sum |

## Code

**Aggregate recomputation.** `pull` rebuilds the four summaries of a node from its children after any structural change.

```cpp
void pull(int node) {
  int left = leftChild[node];
  int right = rightChild[node];
  subtreeSize[node] = subtreeSize[left] + subtreeSize[right] + 1;
  totalSum[node] = totalSum[left] + totalSum[right] + value[node];
  long long throughNode = totalSum[left] + value[node];
  bestPrefix[node] = std::max(std::max(bestPrefix[left], throughNode),
                             throughNode + bestPrefix[right]);
  long long fromRight = totalSum[right] + value[node];
  bestSuffix[node] = std::max(std::max(bestSuffix[right], fromRight),
                             fromRight + bestSuffix[left]);
  long long crossing = std::max(0LL, bestSuffix[left]) + value[node] +
                       std::max(0LL, bestPrefix[right]);
  bestSubarray[node] =
      std::max(std::max(bestSubarray[left], bestSubarray[right]), crossing);
}
```

**Position split.** `splitTree` walks one path, carrying the remaining prefix length, and pulls every visited node on the way back.

```cpp
void splitTree(int node, int prefixLength, int& first, int& second) {
  if (node == 0) {
    first = 0;
    second = 0;
    return;
  }
  if (subtreeSize[leftChild[node]] < prefixLength) {
    first = node;
    splitTree(rightChild[node], prefixLength - subtreeSize[leftChild[node]] - 1,
              rightChild[node], second);
    pull(first);
  } else {
    second = node;
    splitTree(leftChild[node], prefixLength, first, leftChild[node]);
    pull(second);
  }
}
```

## Complexity

| phase | time | space |
|---|---|---|
| build | O(N log N) expected | O(N) |
| insert, delete, replace | O(log N) expected | O(1) |
| range query | O(log N) expected | O(1) |

| measure | Big O |
|---|---|
| time | O((N + Q) log(N + Q)) expected |
| space | O(N + Q) |

The randomized priorities keep the treap balanced in expectation; the fixed xorshift generator makes the shape deterministic and reproducible.
