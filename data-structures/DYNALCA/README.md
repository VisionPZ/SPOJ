# DYNALCA - Dynamic LCA (SPOJ)

<https://www.spoj.com/problems/DYNALCA/>

## Problem

A forest of rooted trees starts as N single vertices (N up to 100000). M queries (M up to 100000) maintain it:

| query | meaning | guarantee |
|---|---|---|
| `link A B` | add edge A-B, making A a child of B | A is a root, A and B are in different trees |
| `cut A` | remove the edge from A to its parent | A is a non-root |
| `lca A B` | print the lowest common ancestor of A and B | A and B are in the same tree |

Sample:

```
5 9
lca 1 1
link 1 2
link 3 2
link 4 3
lca 1 4
lca 3 4
cut 4
link 5 3
lca 1 5
```

Output:

```
1
2
3
2
```

## Idea

A link-cut tree keeps the rooted forest as a set of preferred paths, each one stored in a splay tree ordered by depth. Every vertex has two child pointers and one parent pointer; the parent pointer of an auxiliary root is its path-parent, the hook to the next path above. The represented trees are never re-rooted, so no reversal flag is needed: `link` hangs a root under another vertex, `cut` detaches a vertex from its parent, and `lca` is read off the last vertex touched by two `access` calls.

## Why It Works

1. `access(x)` walks from x to the represented root, splaying each vertex and replacing its right child by the previously visited one, so afterwards the whole root-to-x path is one preferred path in one splay tree.
2. `link A B` is `access(A)` followed by `parent[A] = B`: A is a root, so after its access A is the splay root with no path-parent, and B becomes its path-parent.
3. `cut A` is `access(A)` then `splay(A)`: after the access, the left subtree of A is exactly the path from the root to A's parent, so clearing that child and its parent pointer removes only the parent edge.
4. `lca A B` is `access(A)` then `access(B)`: during the second access the walk enters the root-to-A preferred path at the first ancestor of B that lies on it, and splaying that vertex makes it the splay root, ending the walk and returning exactly the lowest common ancestor.
5. Amortized splay analysis bounds the total work: every access costs O(log N) amortized, so M queries cost O(M log N).

## Code

```cpp
static int access(int x) {
    int last = 0;
    while (x != 0) {
        splay(x);
        child[x][1] = last;
        last = x;
        x = parent[x];
    }
    return last;
}
```

```cpp
            access(a);
            splay(a);
            int left = child[a][0];
            child[a][0] = 0;
            if (left != 0) parent[left] = 0;
```

```cpp
            access(a);
            std::printf("%d\n", access(b));
```

## Complexity

| phase | time | space |
|---|---|---|
| one link, cut or lca | O(log N) amortized | O(N) |
| all M queries | O(M log N) amortized | O(N) |
