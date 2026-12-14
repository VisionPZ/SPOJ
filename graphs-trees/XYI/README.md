# XYI - Chromosome (SPOJ)

<https://www.spoj.com/problems/XYI/>

## Problem

Each test case is a connected graph of N nodes and M edges, drawn as a chromosome. Classify it as X, Y, I, or NotValid. The picture defines the three shapes: X is four straight arms meeting at one node, Y is three straight arms meeting at one node, and I is one straight line. An arm holds any number of nodes and edges, but it never bends or branches.

The input starts with T. Each case gives N and M, then M lines with one edge `U V` (nodes numbered 1 to N).

| item | bound |
|---|---|
| cases T | up to 200 |
| nodes N | 4 to 500 |
| edges M | 3 to (N × N - 1) / 2 |
| graph | connected, at most one edge per pair |
| time / source limit | 0.5 s / 50000 B |

Sample:

```
2
4 4
1 2
2 3
3 4
4 1
4 3
1 2
2 3
2 4
```

Output (`Case T: Z` for each case):

```
Case 1: NotValid
Case 2: Y
```

## Idea

Every valid chromosome is a tree: a straight arm never closes into a loop. So first check that the graph is connected and has exactly N-1 edges. Then look at the degree of each node, like counting how many branch tips meet at a joint.

- all degrees at most 2: one line, so `I`.
- exactly one node of degree 3: three arms, so `Y`.
- exactly one node of degree 4: four arms, so `X`.
- anything else, including a degree-5 hub or two branch nodes, is `NotValid`.

A single pass over the edges fills the degrees and joins the nodes in a union-find, so one case costs O(N+M). A naive per-pair matrix scan would cost O(N²) even for the sparse graphs the judge sends.

## Why It Works

1. A connected graph with M = N-1 edges is a tree, and a tree with all degrees at most 2 is a path, which is the I shape.
2. In a tree, sum over nodes of (degree - 2) equals -2, so exactly three leaves force exactly one degree-3 node, and exactly four leaves force either one degree-4 node or two degree-3 nodes.
3. Checking the branch count directly rejects the second option, so one degree-4 node is exactly the X shape.
4. A cycle, a second component, a degree-5 hub, or a loop on an arm all break one of the tests, and each is NotValid in the picture.

| term | meaning |
|---|---|
| `componentCount` | number of connected pieces |
| `edgeCount` | M, must be N-1 for a tree |
| `branchCount` | nodes with degree above 2 |
| `maxDegree` | largest degree |

Worked example on the second sample case, edges 1-2, 2-3, 2-4: degrees are 1, 3, 1, 1; component count 1; edges 3 = N-1; one branch node of degree 3, so the answer is `Y`.

## Code

Union-find joins the endpoints of every edge; the root scan then counts components.

```cpp
      int firstRoot = findRoot(parent, first);
      int secondRoot = findRoot(parent, second);
      if (firstRoot != secondRoot) parent[firstRoot] = secondRoot;
```

Degree profile: a tree is classified by its single branch node, if any.

```cpp
    if (valid && componentCount == 1 && edgeCount == nodeCount - 1) {
      if (branchCount == 0) {
        label = "I";
        labelLength = 1;
      } else if (branchCount == 1 && maxDegree == 3) {
        label = "Y";
        labelLength = 1;
      } else if (branchCount == 1 && maxDegree == 4) {
        label = "X";
        labelLength = 1;
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| read and parse one case | O(N + M) | O(N) |
| union-find and degree pass | O(N + M) alpha(N) | O(N) |
| all T cases | O(total input) | O(N) |

| measure | Big O |
|---|---|
| time | linear in the input size |
| space | O(N) |

The naive alternative builds an N by N matrix per case, O(N²) time and space even when M is small.
