# CHAIN — Strange Food Chain (SPOJ)

<https://www.spoj.com/problems/CHAIN/>

## Problem

There are three kinds of animals: A eats B, B eats C, C eats A. Given n animals and k statements of the form `1 x y` (x and y are the same kind) or `2 x y` (x eats y), count the statements that are false: one is false when x or y exceeds n, when it claims an animal eats itself, or when it contradicts an earlier true statement.

Input is t blocks; each block starts with n and k followed by k triples. Output one false-statement count per block.

| item | bound |
|---|---|
| blocks t | several |
| animals n | 1 to 50000 |
| statements k | 1 to 100000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1
100 7
1 101 1
2 1 2
2 2 3
2 3 3
1 1 3
2 3 1
1 5 5
```

Output:

```
3
```

## Idea

Track each animal's kind relative to a representative with a weighted union-find: `relation[x]` is `(kind[x] - kind[parent[x]]) mod 3`. A same-kind statement needs `kind[x] == kind[y]`, and an eats statement needs `kind[x] == kind[y] + 1`. Two animals in one set are consistent exactly when their relation difference matches; otherwise the statement is false. When they are in different sets, the statement joins the sets with the relation that makes it true.

The mod-3 arithmetic encodes the cycle A eats B, B eats C, C eats A.

## Why It Works

1. Each statement only fixes a difference between two kinds, so every true set of statements describes one connected component up to a global offset.
2. `relation` composes along a path to the root, so `find` gives each animal's kind offset from its representative.
3. Within a component, the statement is true exactly when the offset difference equals the wanted value (0 for same kind, 1 for eats).
4. Across components, any difference can be satisfied, so joining with the matching relation never loses a solution.
5. Union by size keeps the tree shallow, and path compression keeps later finds nearly constant.

| term | meaning |
|---|---|
| `parent[x]` | representative of the animal's set |
| `relation[x]` | `(kind[x] - kind[parent[x]]) mod 3` |
| `size[x]` | set size at a root, for union by size |
| `target` | the relation the new root needs for the statement to hold |

## Code

**Finding a representative.** The offset accumulates along the path and the path is compressed.

```cpp
  int find(int node) {
    if (parent[node] == node) return node;
    const int root = find(parent[node]);
    relation[node] = (relation[node] + relation[parent[node]]) % 3;
    parent[node] = root;
    return root;
  }
```

**Checking or joining.** A known pair is compared; an unknown pair is linked with the relation that satisfies the statement.

```cpp
      if (firstRoot == secondRoot) {
        const int difference = (firstRelation - secondRelation + 3) % 3;
        const int wanted = (kind == 1) ? 0 : 1;
        if (difference != wanted) falseCount++;
        continue;
      }
      const int target = (kind == 1)
          ? (secondRelation - firstRelation + 3) % 3
          : (secondRelation + 1 - firstRelation + 3) % 3;
      if (sets.size[firstRoot] < sets.size[secondRoot]) {
        sets.parent[firstRoot] = secondRoot;
        sets.relation[firstRoot] = target;
        sets.size[secondRoot] += sets.size[firstRoot];
      } else {
        sets.parent[secondRoot] = firstRoot;
        sets.relation[secondRoot] = (3 - target) % 3;
        sets.size[firstRoot] += sets.size[secondRoot];
      }
```

A fresh disjoint set is built per block, so blocks cannot leak state into each other.

## Complexity

| phase | time | space |
|---|---|---|
| each statement | O(alpha(n)) amortized | O(n) |
| one block | O((n + k) alpha(n)) | O(n) |

| measure | Big O |
|---|---|
| time | O((n + k) alpha(n)) per block |
| space | O(n) |

Path compression alone is nearly enough; with union by size the amortized cost is the inverse Ackermann factor.
