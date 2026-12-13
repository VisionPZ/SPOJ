# SOCNETC - Social Network Community (SPOJ)

<https://www.spoj.com/problems/SOCNETC/>

## Problem

A social network starts with N users, each alone in a community of size 1, and no community may ever exceed M members. Three queries follow:

| query | meaning |
|---|---|
| `A x y` | merge the communities of x and y, but only if the merged size stays <= M |
| `E x y` | print `Yes` when x and y share a community, else `No` |
| `S x` | print the size of the community containing x |

| item | bound |
|---|---|
| users N | 1 to 100000 |
| max community M | 1 to 100000 |
| queries Q | 1 to 200000 |

Sample:

```
5 3
8
S 2
A 2 3
E 2 3
S 2
A 4 5
A 3 5
E 3 5
S 3
```

Output:

```
1
Yes
2
No
2
```

## Idea

The communities are a partition of the users, so keep them in a disjoint-set forest. Every root stores the size of its community. A friend request `A x y` is applied only when the two roots differ and `size[x] + size[y] <= M`; otherwise it is ignored. `E` compares roots and `S` prints the size stored at a root.

## Why It Works

1. A disjoint-set forest represents exactly a partition: each user has one root and every root owns one community.
2. The statement accepts a request exactly when the merger keeps the community at most M, which is the test `size[a] + size[b] <= M` on the two roots; when x and y already share a root nothing changes.
3. Union by size bounds the tree height by `log N`, and path compression flattens every walked path, so each query is near constant.
4. `E` answers `Yes` exactly when both users have the same root, and `S` reads the size at that root.

| term | meaning |
|---|---|
| `parent[u]` | next node on the path to u's root |
| `communitySize[r]` | members of the community whose root is r |

## Code

```cpp
int findRoot(std::vector<int>& parent, int node) {
  int root = node;
  while (parent[root] != root) root = parent[root];
  while (parent[node] != root) {
    int next = parent[node];
    parent[node] = root;
    node = next;
  }
  return root;
}
```

```cpp
      if (firstRoot != secondRoot &&
          communitySize[firstRoot] + communitySize[secondRoot] <= maxCommunity) {
        if (communitySize[firstRoot] < communitySize[secondRoot]) {
          int swap = firstRoot;
          firstRoot = secondRoot;
          secondRoot = swap;
        }
        parent[secondRoot] = firstRoot;
        communitySize[firstRoot] += communitySize[secondRoot];
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| Q queries | O(Q * alpha(N)) | O(N) |
| whole run | O((N + Q) * alpha(N)) | O(N) |

| measure | Big O |
|---|---|
| time | near linear in the input |
| space | O(N) |
