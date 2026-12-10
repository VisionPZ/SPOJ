# PT07X — Vertex Cover (SPOJ)

<https://www.spoj.com/problems/PT07X/>

## Problem

An unweighted undirected tree is given. Find the smallest set of vertices such that every edge has at least one endpoint in the set, and print its size.

Input is N, then N − 1 edge lines with two node numbers each. Node numbers run from 1 to N.

| item | bound |
|---|---|
| nodes N | 1 to 100000 |
| judge limit | 1 s to 3 s, 1536 MB, 50000 B source |

Sample:

```
3
1 2
1 3
```

Output:

```
1
```

The set `{1}` covers both edges.

## Idea

Decide for each node whether it joins the cover, and let the children's decisions follow. If a node stays out, every child must be in. If it joins, each child is free to choose its cheaper option. This is like paying a toll at a gate: either you pay at the gate yourself or every road through it must be paid elsewhere.

The tree is rooted once, a post-order list is built with an explicit stack, and two values per node are filled from the leaves up. Recursion is avoided so a path of 100000 nodes cannot overflow the call stack.

Trying every subset costs 2 to the N, impossible at N = 100000.

## Why It Works

1. Rooting the tree turns every edge into a parent–child pair.
2. If a node is outside the cover, each child must be inside, or the edge between them would be uncovered.
3. If a node is inside, each child contributes the smaller of its two values.
4. The two rules depend only on children, so a leaf-to-root pass computes them exactly.
5. The root's answer is the smaller of its two values.

| term | meaning |
|---|---|
| `excluded[u]` | best cover size in u's subtree when u is outside |
| `included[u]` | best cover size in u's subtree when u is inside |
| `order` | pre-order list, processed backwards |

A worked trace on the path `1 2 3`:

| node | excluded | included |
|---|---|---|
| 3 | 0 | 1 |
| 2 | 1 | 1 |
| 1 | 1 | 2 |

The root's minimum is 1, matching the sample.

## Code

**Iterative pre-order.** The stack builds an order list so children come after parents.

```nim
  var parent = newSeq[int](nodeCount + 1)
  var order = newSeq[int](nodeCount)
  var stack = newSeq[int](nodeCount)
  var stackTop = 0
  var orderCount = 0
  parent[1] = 0
  stack[stackTop] = 1
  stackTop += 1
  while stackTop > 0:
    stackTop -= 1
    let u = stack[stackTop]
    order[orderCount] = u
    orderCount += 1
    var edge = head[u]
    while edge != -1:
      let w = edgeTo[edge]
      if w != parent[u]:
        parent[w] = u
        stack[stackTop] = w
        stackTop += 1
      edge = edgeNext[edge]
```

In a tree every node has one parent, so each node is pushed exactly once.

**Leaf-to-root dynamic program.** Both values are accumulated from the children.

```nim
  var excluded = newSeq[int](nodeCount + 1)
  var included = newSeq[int](nodeCount + 1)
  for position in countdown(orderCount - 1, 0):
    let u = order[position]
    included[u] += 1
    var edge = head[u]
    while edge != -1:
      let w = edgeTo[edge]
      if w != parent[u]:
        included[u] += min(excluded[w], included[w])
        excluded[u] += included[w]
      edge = edgeNext[edge]
```

Processing the pre-order backwards visits every child before its parent, so the values are ready.

## Complexity

| phase | time | space |
|---|---|---|
| read tree | O(N) | O(N) |
| pre-order | O(N) | O(N) |
| dynamic program | O(N) | O(N) |
| output | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(N) |
| space | O(N) |

One pass over the tree replaces the exponential subset search.
