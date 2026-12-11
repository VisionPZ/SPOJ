# COT - Count on a tree (SPOJ)

<https://www.spoj.com/problems/COT/>

## Problem

A weighted tree of N nodes answers M queries `u v k`: the k-th smallest weight on the path from u to v. N and M are up to 100000.

| item | bound |
|---|---|
| nodes N | up to 100000 |
| queries M | up to 100000 |
| weights | signed 32-bit |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
8 5
105 2 9 3 8 5 7 7
1 2
1 3
1 4
3 5
3 6
3 7
4 8
2 5 1
2 5 2
2 5 3
2 5 4
7 8 2
```

Output:

```
2
8
9
105
7
```

## Idea

Compress the weights and build a persistent segment tree where the version of a node is its parent's version plus its own weight, so a version counts the multiset on the root-to-node path. Then the path multiset is `version[u] + version[v] - version[lca] - version[parent[lca]]`, and the k-th smallest is found by descending that difference. LCA uses binary lifting.

## Why It Works

1. A root-path version holds exactly the weights from the root to that node.
2. Adding u and v counts the two branches, and subtracting the lca and its parent removes the shared prefix exactly once.
3. The difference tree has the path's counts, so descending by left-subtree counts yields the k-th smallest.
4. Sharing nodes between versions keeps the memory at O(N log N).

| term | meaning |
|---|---|
| `root[node]` | persistent version of the root path |
| `leftChild`, `rightChild`, `nodeCount` | persistent nodes |
| `up` | lifting table for the LCA |

## Code

```cpp
  const int middle = (leftBound + rightBound) / 2;
  const int leftCount = nodeCount[leftChild[first]] + nodeCount[leftChild[second]]
      - nodeCount[leftChild[common]] - nodeCount[leftChild[above]];
  if (rank <= leftCount) {
    return kthSmallest(leftChild[first], leftChild[second], leftChild[common],
                       leftChild[above], leftBound, middle, rank);
  }
  return kthSmallest(rightChild[first], rightChild[second], rightChild[common],
                     rightChild[above], middle + 1, rightBound, rank - leftCount);
```

## Complexity

| phase | time | space |
|---|---|---|
| build | O(N log N) | O(N log N) |
| one query | O(log N) | O(1) |

| measure | Big O |
|---|---|
| time | O((N + M) log N) |
| space | O(N log N) |
