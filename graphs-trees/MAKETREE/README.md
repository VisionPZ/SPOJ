# MAKETREE - Hierarchy (SPOJ)

<https://www.spoj.com/problems/MAKETREE/>

## Problem

N students form a company hierarchy: each has exactly one boss except the main boss, and bosses outrank their subordinates. The K most successful students (numbered 1..K) each state W wishes: they want to be the superior (an ancestor) of the listed students. Print the boss of every student, 0 for the main boss, for any hierarchy that satisfies all wishes.

| item | bound |
|---|---|
| students N | up to 100000 |
| successful K | less than N |
| wishes W per student | 1 to 10 |
| judge limit | 1 s, 1536 MB |

Sample:

```
4 2
1 3
2 3 4
```

One valid output:

```
2
0
1
2
```

## Idea

Draw a directed edge from each successful student to every student he wishes to outrank. A hierarchy satisfying the wishes is exactly a tree whose ancestor relation contains these edges, so any topological order of this graph works: chain the nodes of one topological order into a path, with each node's boss being the previous node in the order. Every edge then points forward in the path, so its tail is an ancestor of its head.

## Why It Works

1. A solution exists, so the wish graph is acyclic and a topological order contains every node.
2. In a path built from a topological order, a node's ancestors are exactly the nodes before it.
3. Every wish edge A -> B has A before B in the order, so A is an ancestor of B.
4. Each node has at most one boss in the path, and the first node has none, so it is a valid hierarchy.

| term | meaning |
|---|---|
| `adjacency` | wished subordinates of each successful student |
| `indegree` | remaining wishes pointing at a node |
| `order` | topological order from Kahn's algorithm |
| `parent` | boss of each node, 0 for the first in order |

## Code

```cpp
    std::queue<int> ready;
    for (int v = 1; v <= n; ++v) {
        if (indegree[v] == 0) {
            ready.push(v);
        }
    }
```

```cpp
    std::vector<int> parent(n + 1, 0);
    for (std::size_t i = 1; i < order.size(); ++i) {
        parent[order[i]] = order[i - 1];
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| topological sort | O(N + E) | O(N + E) |
| chain and output | O(N) | O(N) |

E is the total number of wishes, at most 10 per successful student.
