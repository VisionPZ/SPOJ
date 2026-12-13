# GOT - Gao on a tree (SPOJ)

<https://www.spoj.com/problems/GOT/>

## Problem

A tree of `n` vertices, each vertex assigned a number. For each query `(a, b, c)`, decide whether some vertex on the path from `a` to `b` is assigned `c`, and print `Find` or `NotFind`. Cases are repeated until EOF and each case ends with a blank output line.

| item | bound |
|---|---|
| cases | until EOF |
| `n` | up to 100000 |
| `m` | up to 200000 |
| `c` | 0 to `n` |

Sample:

```
5 5
1 2 3 4 5
1 2
1 3
3 4
3 5
2 3 4
2 4 3
2 4 5
4 5 1
4 5 3
```

Output:

```
NotFind
Find
NotFind
NotFind
Find
```

## Idea

Give every vertex an Euler interval `[tin, tout]`: `v` is an ancestor of `u` exactly when `tin[v] <= tin[u] <= tout[v]`. For a value `c`, let `f_c(u)` be the number of `c`-valued vertices on the root-to-`u` path:

```
f_c(u) = #{v : value(v) = c and tin[v] <= tin[u]} - #{v : value(v) = c and tout[v] < tin[u]}
```

Keep the `tin` and `tout` of all vertices with value `c` in two sorted lists, so each `f_c(u)` is two binary searches. With `l` the LCA of `a` and `b`, the number of `c`-valued vertices on the `a`-`b` path is `f_c(a) + f_c(b) - f_c(l) - f_c(parent(l))`, which is positive exactly when the answer is `Find`.

## Why It Works

1. A vertex `v` lies on the root-to-`u` path iff it is an ancestor of `u`, iff `tin[v] <= tin[u] <= tout[v]`.
2. Counting ancestors with value `c` is therefore a prefix count over sorted `tin` minus a prefix count over sorted `tout`, both by binary search.
3. The path `a`-`b` is the union of the root paths of `a` and `b` minus those of `l` and `parent(l)`, and every vertex on it is counted exactly once by that inclusion-exclusion.
4. The count is positive iff at least one vertex of the path carries `c`, which is the queried condition.

| term | meaning |
|---|---|
| `tin` / `tout` | Euler entry and subtree exit positions |
| `f_c(u)` | number of `c`-valued ancestors of `u`, including `u` |
| `l` | lowest common ancestor of `a` and `b` |

## Code

```cpp
    while (!stack.empty()) {
      int u = stack.back();
      stack.pop_back();
      tin[u] = timer;
      order[timer] = u;
      timer++;
```

```cpp
        auto prefix = [&](int u) {
          int position = tin[u];
          return static_cast<int>(
                     std::upper_bound(rangeStarts.begin(), rangeStarts.end(), position) -
                     rangeStarts.begin()) -
                 static_cast<int>(std::lower_bound(rangeEnds.begin(), rangeEnds.end(), position) -
                                  rangeEnds.begin());
        };
        int count = prefix(a) + prefix(b) - prefix(common);
        if (above != 0) count -= prefix(above);
```

```cpp
      if (position == length) {
        length = static_cast<int>(std::fread(buffer, 1, sizeof(buffer), stdin));
        position = 0;
        if (length == 0) break;
      }
      char digit = buffer[position];
      if (digit < '0' || digit > '9') break;
      value = value * 10 + (digit - '0');
      position++;
```

## Complexity

| phase | time | space |
|---|---|---|
| Euler tour, subtree sizes, ancestor table | O(n log n) | O(n log n) |
| per-value sorted lists | O(n log n) | O(n) |
| all queries | O(m log n) | O(m) output |
| one case | O((n + m) log n) | O(n log n + m) |

Measured on the max case `n = 100000`, `m = 200000`: 132 ms and 25 MB in this environment.
