# OTOCI - OTOCI (SPOJ)

<https://www.spoj.com/problems/OTOCI/>

## Problem

N icy islands (N up to 30000), each with a penguin count between 0 and 1000, start with no bridges between them. Q commands (Q up to 300000) maintain the forest:

| command | meaning | response |
|---|---|---|
| `bridge A B` | add edge A-B if A and B are not already connected (A != B) | `yes` and the bridge is built, or `no` |
| `penguins A X` | recount island A, it now has X penguins | none |
| `excursion A B` | tourists travel from A to B if possible | sum of penguins on the A-B path, or `impossible` |

The sample input

```
5
4 2 4 5 6
10
excursion 1 1
excursion 1 2
bridge 1 2
excursion 1 2
bridge 3 4
bridge 3 5
excursion 4 5
bridge 1 3
excursion 2 4
excursion 2 5
```

produces

```
4
impossible
yes
6
yes
yes
15
yes
15
16
```

## Idea

A link-cut tree stores the forest as preferred paths, each one a splay tree ordered by depth. Every vertex carries its penguin count, and every splay node stores the sum of its auxiliary subtree. `bridge` tests connectivity with `find_root` and otherwise links one tree under the other; `penguins` splays the vertex and rewrites its value; `excursion` makes A the represented root of its tree and then accesses B, so B's splay tree is exactly the A-B path and its aggregate is the answer.

A reversal flag handles `make_root`: after `access(A)`, A is the root of the auxiliary tree holding the old root-to-A path, so flipping the flag re-roots the represented tree at A. The flag is pushed down before every rotation.

## Why It Works

1. `access(x)` walks from x to the represented root, splaying each vertex and replacing its right child with the previously visited vertex, so afterwards the whole root-to-x path is one preferred path in one splay tree and x is its splay root.
2. `find_root(x)` is `access(x)` followed by walking left as far as possible: the leftmost node of the splay tree is the represented root. Two vertices are connected exactly when their represented roots are equal.
3. `link(A, B)` is `make_root(A)` followed by `parent[A] = B`: A becomes the represented root of its tree, and B becomes its path-parent, joining the two trees without changing any aggregates.
4. `make_root(A)` is `access(A)` plus a reversal flag on A: the path from the old root to A is exactly the auxiliary tree of A, and reversing it makes A the new represented root. `push` swaps the children and propagates the flag lazily.
5. `update(A, X)` is `access(A)` then `value[A] = X` then `pull(A)`: after the access A is the splay root, so one pull repairs every aggregate above it.
6. For `excursion A B`: `make_root(A)` then `access(B)` leaves exactly the A-B path in B's splay tree, so `total[B]` is the path sum; `find_root` equality decides `impossible` first.
7. Amortized splay analysis bounds every access by O(log N), so all Q commands cost O(Q log N) total.

## Code

```cpp
static void access(int x) {
    int last = 0;
    int y = x;
    while (y != 0) {
        splay(y);
        child[y][1] = last;
        pull(y);
        last = y;
        y = parent[y];
    }
    splay(x);
}
```

```cpp
static long long path_sum(int a, int b) {
    make_root(a);
    access(b);
    return total[b];
}
```

```cpp
        if (operation[0] == 'b') {
            if (find_root(a) == find_root(b)) {
                std::printf("no\n");
            } else {
                link(a, b);
                std::printf("yes\n");
            }
```

## Complexity

| phase | time | space |
|---|---|---|
| one bridge, penguins or excursion | O(log N) amortized | O(N) |
| all Q commands | O(Q log N) amortized | O(N) |
