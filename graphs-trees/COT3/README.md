# COT3 - Combat on a tree (SPOJ)

<https://www.spoj.com/problems/COT3/>

## Problem

A tree of N nodes is given, each node black or white. A move picks a white node v and colors every white node on the path from node 1 to v black. The player who takes the last turn wins, Alice moves first. Print every first move that wins, in ascending order, or -1 when Alice cannot win.

| item | bound |
|---|---|
| N | 1 to 100000 |
| node color | 0 (white) or 1 (black) |
| source limit | 50000 bytes |

Sample 1:

```
8
1 1 0 1 0 0 1 0
1 2
1 3
2 6
3 4
3 5
5 7
7 8
```

Output:

```
5
```

## Idea

Black nodes never change, so contract every white node onto its nearest white ancestor: the white nodes form a forest and a move deletes exactly the root-to-v chain of one tree, promoting the hanging side branches to new roots. Each white tree is an independent impartial game and the position value is the xor of the tree values.

For a rooted white tree T let `g(T)` be its Grundy value, `X(T)` the xor of the children's Grundy values, and `K(T) = X(T) xor g(T)`. Deleting the chain `u0=root, ..., uk=v` leaves, at each `ui`, all children except `u(i+1)`, so the option value is

```
option(v) = X(root) xor K(u1) xor ... xor K(uk)
```

Writing `O(T)` for the set of option values, `D(T) = O(T) xor g(T)` and `E(T) = {0} union all D(children)`, one gets `D(T) = E(T) xor K(T)` and `g(T) = mex(E(T) xor X(T))`. The set `E` is kept as a binary trie with a lazy xor tag, children tries are merged destructively, and the mex under xor walks the trie, skipping a bit whenever the matching subtree is full.

For the answer, the total is `G = xor of g over white-tree roots`. A first move at v wins exactly when the resulting position has value 0, that is `option(v) = G xor g(root)`. Keeping `P(v) = xor of K` along the white path from the tree root to v (root excluded), `option(v) = X(root) xor P(v)`, so one top-down pass collects every winning node.

## Why It Works

1. A black node can never be colored again and never blocks a white path above it, so replacing each white node's parent by its nearest white ancestor preserves every legal move.
2. After deleting a root-to-v chain, no remaining white node in a hanging branch has a white ancestor left on the chain, so the branches are separate games and their Grundy values xor.
3. The chain deletion removes, for each path node `ui`, exactly its children other than `u(i+1)`, giving `option(v) = xor of X(ui) xor g(u(i+1)) = X(root) xor xor of K(u1..uk)`.
4. Hence `O(T) = {X} union over children c of (X xor g(c) xor O(c))`; xoring every element by `g(T)` turns it into `D(T) = K(T) xor ({0} union all D(c))`, and the mex definition gives `g(T) = mex(E(T) xor X(T))`.
5. A trie node stores how many distinct values its subtree holds; a subtree at bit b is full exactly when that count is `2^b`, which is the test the mex walk uses to decide whether it may set bit b and move to the other branch.
6. Merging is destructive and every trie node belongs to one set afterwards, so the union of all children sets costs no more than the total number of trie nodes.
7. The position after a first move at v is the disjoint sum of the side branches, so it is losing for the opponent exactly when its value is 0, which is the condition `P(v) = X(root) xor G xor g(root)` checked in the final pass.

## Code

```cpp
static int mexWithXor(int root, int xorValue) {
    int result = 0;
    for (int bit = BITS - 1; bit >= 0 && root; --bit) {
        pushDown(root, bit);
        int side = (xorValue >> bit) & 1;
        int zeroSide = side ? child1[root] : child0[root];
        if (zeroSide && countv[zeroSide] == (1 << bit)) {
            result |= 1 << bit;
            root = side ? child0[root] : child1[root];
        } else {
            root = zeroSide;
        }
    }
    return result;
}
```

```cpp
        int root = insertValue(rootTrie[u], 0, BITS - 1);
        grundy[u] = mexWithXor(root, childXor[u]);
        keyValue[u] = childXor[u] ^ grundy[u];
        lazyXor[root] ^= keyValue[u];
        rootTrie[u] = root;
        int up = nearestWhite[u];
        if (up == -1) {
            total ^= grundy[u];
        } else {
            rootTrie[up] = mergeTrie(rootTrie[up], root, BITS - 1);
            childXor[up] ^= grundy[u];
        }
```

```cpp
    if (total == 0) {
        printf("-1\n");
        return 0;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| build white forest | O(N) | O(N) |
| trie insert, merge, mex | O(N log V) | O(N log V) |
| collect winning nodes | O(N) | O(N) |

`V` is the largest Grundy value, at most N, so `log V` is at most 17 and the fixed depth is 20.

| measure | Big O |
|---|---|
| time | O(N log N) |
| space | O(N log N) |
