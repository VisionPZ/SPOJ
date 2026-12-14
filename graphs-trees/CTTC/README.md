# CTTC - Counting the children (SPOJ)

<https://www.spoj.com/problems/CTTC/>

## Problem

A DFS traversal of a rooted tree is recorded as a sequence of node labels, where every node is written once when it is entered and once when it is left. Given that sequence (root is always node 1), print for every node how many children it has.

| item | bound |
|---|---|
| cases t | up to 20 |
| nodes n | up to 100 |
| sequence length | 2n per case |
| node labels | 1 to n |

Sample input:

```
2
3
1 2 2 3 3 1
6
1 2 4 4 2 3 5 5 6 6 3 1
```

Sample output:

```
Case 1:
1 -> 2
2 -> 0
3 -> 0

Case 2:
1 -> 2
2 -> 1
3 -> 2
4 -> 0
5 -> 0
6 -> 0
```

## Idea

The sequence is an Euler tour of the tree, so the node that is currently open is the parent of every node that is opened next. Keep an explicit stack of open nodes: the first occurrence of a node pushes it and increments the child counter of the node below it on the stack; its second occurrence pops it.

## Why It Works

1. In a DFS Euler tour each node appears exactly twice, first on entry and later on exit.
2. When a node is entered, the open nodes on the stack are exactly its ancestors, and the top of the stack is its parent, so incrementing the top node's counter records exactly one child edge.
3. Leaving a node pops it, restoring the stack to the parent and keeping the invariant for the next token.
4. Every edge is counted once, when its child is entered, so after the tour each counter equals the number of children.

| term | meaning |
|---|---|
| `stack` | open nodes on the current DFS path |
| `seen[node]` | whether the first occurrence was already processed |

## Code

```cpp
      if (seen[node] == 0) {
        seen[node] = 1;
        if (top > 0) children[stack[top - 1]]++;
        stack[top++] = node;
      } else {
        top--;
      }
```

```cpp
    std::printf("Case %d:\n", caseIndex);
    for (int node = 1; node <= nodeCount; node++) {
      std::printf("%d -> %d\n", node, children[node]);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n) | O(n) |
| all cases | O(sum of n) | O(n) |

| measure | Big O |
|---|---|
| time | linear in the sequence length |
| space | O(n) for the stack and counters |
