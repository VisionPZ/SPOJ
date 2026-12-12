# FRNDCIRC - Friend Circle (SPOJ)

<https://www.spoj.com/problems/FRNDCIRC/>

## Problem

People form mutual friendships one relation at a time. After each relation, print the number of people in the combined circle of the two friends.

| item | bound |
|---|---|
| cases T | up to 10 |
| relations N per case | up to 100000 |
| name length | up to 20 characters |

Sample input:

```
1
4
Lucy Patty
Patty Alice
Alice Mira
Tiffany Jayden
```

Sample output:

```
2
3
4
2
```

## Idea

Keep each circle as a disjoint set: one parent pointer per person and the circle size stored at its root. Every relation unions the two roots; the answer is the size of the merged root. Union by size keeps trees shallow, path compression flattens them on every find, and names are interned to integer ids per test case.

## Why It Works

1. A circle is exactly a connected component of the mutual-friendship graph.
2. Union-find stores each component as a tree whose root carries the component size.
3. Attaching the smaller root under the larger one bounds tree depth by the logarithm of the component size.
4. Path compression rewrites every visited node to point near the root, so later finds are amortized near constant.

```cpp
    while (parent_[node] != node) {
      parent_[node] = parent_[parent_[node]];
      node = parent_[node];
    }
```

5. When both people already share a root, the circle is unchanged and its size is printed.
6. The id map and the disjoint set are rebuilt per test case, so equal names in different cases stay independent.

## Code

```cpp
      int firstId = ids.try_emplace(firstName, nextId).first->second;
      if (firstId == nextId) nextId++;
```

```cpp
    if (size_[first] < size_[second]) std::swap(first, second);
    parent_[second] = first;
    size_[first] += size_[second];
```

## Complexity

| phase | time | space |
|---|---|---|
| one relation | O(alpha(n)) amortized | O(n) |
| whole test case | O(N alpha(N)) | O(N) |

| measure | Big O |
|---|---|
| time | near linear in the number of relations |
| space | O(number of distinct names) |
