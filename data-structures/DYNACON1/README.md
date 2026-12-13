# DYNACON1 - Dynamic Tree Connectivity (SPOJ)

<https://www.spoj.com/problems/DYNACON1/>

## Problem

A forest of unrooted trees initially consists of N single-vertex trees (N up to 100000). M queries (M up to 100000) maintain it:

| query | meaning | guarantee |
|---|---|---|
| `add A B` | insert edge A-B | no path between A and B |
| `rem A B` | delete edge A-B | edge A-B exists |
| `conn A B` | print YES if connected, else NO | A and B differ |

Sample:

```
5 11
conn 1 5
add 1 2
add 1 3
add 3 4
add 5 4
conn 1 5
rem 4 5
conn 1 5
rem 3 4
add 3 5
conn 1 5
```

Output:

```
NO
YES
NO
YES
```

## Idea

A link-cut tree represents each tree of the forest as a set of preferred paths, each path stored in a splay tree. `add` is `link`, `rem` is `cut`, and `conn` compares the represented-tree roots returned by `find_root`. Every vertex keeps only two child pointers, one parent pointer and one reversal flag, so the whole structure is a handful of flat arrays.

## Why It Works

1. `access(x)` makes the path from the represented-tree root to x preferred and splays x to the top of its auxiliary tree; the parent pointer of an auxiliary root points to its path-parent, which is exactly the hook between splay trees.
2. `make_root(x)` is `access(x)`, `splay(x)`, then a lazy reversal, so x becomes the represented root while the splay trees keep their shape.
3. `find_root(x)` walks left in x's splay tree after `access(x)`, and the leftmost vertex is the represented root; two vertices are connected iff their roots match.
4. `cut(x, y)` after `make_root(x)` and `access(y)` has x as y's left child with no right child, so detaching that pair removes exactly the edge x-y.
5. `link(x, y)` sets the parent of the root of x's tree to y, which is legal because the queries guarantee x and y lie in different trees.

## Code

```cpp
static void access(int x) {
    for (int y = 0; x != 0; y = x, x = parent[x]) {
        splay(x);
        child[x][1] = y;
    }
}
```

```cpp
static void cut(int x, int y) {
    make_root(x);
    access(y);
    splay(y);
    if (child[y][0] == x && child[x][1] == 0) {
        child[y][0] = 0;
        parent[x] = 0;
    }
}
```

```cpp
static int find_root(int x) {
    access(x);
    splay(x);
    for (;;) {
        push_down(x);
        if (child[x][0] == 0) break;
        x = child[x][0];
    }
    splay(x);
    return x;
}
```

## Complexity

| phase | time | space |
|---|---|---|
| one add, rem or conn | O(log N) amortized | O(N) |
| all M queries | O(M log N) amortized | O(N) |
