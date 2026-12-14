# BTCODE_G - Nivash and Bhoopathi (SPOJ)

<https://www.spoj.com/problems/BTCODE_G/>

## Problem

A tree of N nodes starts uncoloured. Q operations follow: colour one node (each node is coloured at most once, colour 1 to 30), or ask whether the path between a and b is monochromatic. A path containing any uncoloured node answers NO, even when everything on it is uncoloured.

| item | bound |
|---|---|
| N | 1 to 100000 |
| Q | 1 to 200000 |
| colour | 1 to 30 |
| time limit | 0.207 s |
| source limit | 50000 B |

Sample:

```
3
0 1
1 2
7
1 0 11
2 0 1
2 0 2
1 2 12
1 1 11
2 0 1
2 0 2
```

Output:

```
NO
NO
YES
NO
```

## Idea

Keep a disjoint-set structure over coloured nodes: two adjacent nodes belong to the same set exactly when both are coloured with the same colour. When a node is coloured, union it with every neighbour that already carries that colour. A query is YES when a equals b and a is coloured, or when a is coloured and a and b share a set.

## Why It Works

1. Every union joins two nodes of equal colour that are connected by a tree edge, so each set is a connected subtree whose nodes all share one colour.
2. A tree has a unique path between two nodes, and that path lies inside any connected subtree containing both, so sharing a set implies the whole path is one colour.
3. Conversely a monochromatic coloured path has equal colours on every edge, so each edge was unioned and both endpoints ended in one set.
4. Uncoloured nodes are never unioned, so they only match themselves; handling a equals b separately rejects the uncoloured single node.
5. Each edge is examined at most once per endpoint colouring, so all unions together are linear.

| term | meaning |
|---|---|
| `dsuParent` | disjoint-set parent |
| `nodeColor` | colour of a node, 0 while uncoloured |

## Code

```cpp
static int findRoot(int node) {
    while (dsuParent[node] != node) {
        dsuParent[node] = dsuParent[dsuParent[node]];
        node = dsuParent[node];
    }
    return node;
}
```

```cpp
        if (kind == 1) {
            nodeColor[a] = b;
            for (int e = adjacencyHead[a]; e != -1; e = adjacencyNext[e]) {
                int neighbor = adjacencyTo[e];
                if (nodeColor[neighbor] == b) {
                    unionSets(a, neighbor);
                }
            }
        }
```

```cpp
            if (a == b) {
                monochromatic = nodeColor[a] != 0;
            } else if (nodeColor[a] != 0 && findRoot(a) == findRoot(b)) {
                monochromatic = true;
            }
```

## Complexity

| phase | time | space |
|---|---|---|
| reading the tree | O(N) | O(N) |
| each colouring | O(degree) amortized | O(1) |
| each query | O(alpha(N)) | O(1) |
| total | O((N + Q) alpha(N)) | O(N) |

| measure | Big O |
|---|---|
| time | near linear in the input |
| space | O(N) |
