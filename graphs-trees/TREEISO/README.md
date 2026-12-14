# TREEISO - Tree Isomorphism (SPOJ)

<https://www.spoj.com/problems/TREEISO/>

## Problem

Given two undirected trees T1 and T2 on the same N vertices, decide whether some bijection of the vertex sets maps edges of T1 exactly onto edges of T2. Print `YES` or `NO` per test case.

| item | bound |
|---|---|
| cases nTest | up to 400 |
| N per tree | 1 to 100000 |
| sum of N over all cases | 100000 |

Sample:

```
2
4
4 2
4 1
2 3
4 2
2 3
4 1
5
3 4
3 2
3 5
3 1
3 4
4 2
2 5
2 1
```

Output:

```
YES
NO
```

## Idea

An isomorphism must map the center of a tree to the center of the other tree, so peel leaves until one or two centers remain and root each tree there. Then label vertices bottom-up with the AHU canonical form: a node's label is the interned sorted tuple of its children's labels, so two rooted trees get the same label exactly when they are isomorphic. Compare the sorted center labels of both trees.

## Why It Works

1. Repeatedly deleting leaves shrinks a tree to its center: one vertex or two adjacent vertices, and any isomorphism maps the center set onto the center set.
2. Rooting at a center turns the question into rooted isomorphism, because an isomorphism of the unrooted trees can be chosen to map the chosen centers accordingly.
3. Bottom-up, a node's children are fully labelled before it, so interning the sorted tuple of child labels gives equal labels exactly for equal rooted subtrees, by induction on height.
4. Two trees are isomorphic iff their sorted center labels coincide: equal labels give a rooted isomorphism that is also an unrooted one, and an existing isomorphism preserves the label multiset.

| term | meaning |
|---|---|
| `centers` | one or two middle vertices of the tree |
| `ids` | map from sorted child labels to a canonical integer |

## Code

```cpp
  int remaining = n;
  while (remaining > 2) {
    const int layer = static_cast<int>(leaves.size());
    remaining -= layer;
    for (int index = 0; index < layer; index++) {
      const int leaf = leaves.front();
      leaves.pop();
      for (int next : adjacency[leaf]) {
        if (--degree[next] == 1) leaves.push(next);
      }
    }
  }
```

```cpp
  for (int index = n - 1; index >= 0; index--) {
    const int node = order[index];
    std::vector<int> children;
    for (int next : adjacency[node]) {
      if (parent[next] == node) children.push_back(label[next]);
    }
    std::sort(children.begin(), children.end());
    label[node] = ids.emplace(children, static_cast<int>(ids.size())).first->second;
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(N log N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N log N) per tree, from sorting child labels |
| space | O(N) for adjacency, order, labels and the intern table |
