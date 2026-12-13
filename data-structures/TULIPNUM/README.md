# TULIPNUM - Little Tulip's numbers (SPOJ)

<https://www.spoj.com/problems/TULIPNUM/>

## Problem

An array of N positive integers supports q range queries: for each pair i j, count the distinct integers in a[i..j]. Answers are printed per test case under a `Case k:` header. The statement's array never decreases, but the range query is well defined for any array.

| item | bound |
|---|---|
| cases T | up to 15 |
| N per case | up to 100000 |
| queries q per case | up to 100000 |
| values | positive integers, at most 2147483647 |

Sample:

```
2

5 3
1 2 2 4 5
1 2
1 5
4 5

3 1
1 1 1
1 3
```

Output:

```
Case 1:
2
4
2
Case 2:
1
```

## Idea

Two paths share one input reader. When the array never decreases, a run of equal values is contiguous, so a prefix sum over "value changed here" markers answers each query in O(1): distinct in [i, j] is one plus the number of changes strictly inside (i, j]. When the array is not non-decreasing, the sweep with a Fenwick tree of last occurrences answers each query in O(log N).

## Why It Works

1. In a non-decreasing array, a value occupies one contiguous run, so the distinct values in [i, j] are exactly the runs intersecting it.
2. The number of runs intersecting [i, j] is 1 plus the count of positions k in (i, j] with a[k] != a[k-1], which a prefix sum gives in O(1).
3. In the general path, at position r every value seen so far has one Fenwick mark at its last occurrence, so marks in [i, j] count exactly the values present in the range.
4. Moving a mark from the previous occurrence to r preserves that invariant, and queries bucketed by j are answered at the right moment.

| term | meaning |
|---|---|
| `prefixChanges` | change markers for the non-decreasing path |
| `tree` | Fenwick tree over last-occurrence marks |
| `lastPosition` | last seen index for each compressed value |
| `head`, `next` | per-right-endpoint chaining of the queries |

## Code

The whole input is read once with a checked buffered loop and parsed by hand:

```cpp
    while ((got = std::fread(chunk, 1, sizeof chunk, stdin)) > 0) {
      data.insert(data.end(), chunk, chunk + got);
    }
```

The non-decreasing path answers a query from two prefix values:

```cpp
      for (int index = 2; index <= elementCount; index++) {
        prefixChanges[index] = prefixChanges[index - 1] +
                               (values[index - 1] != values[index - 2] ? 1 : 0);
      }
      for (int query = 0; query < queryCount; query++) {
        answer[query] = 1 + prefixChanges[queryRight[query]] -
                        prefixChanges[queryLeft[query]];
      }
```

The general path moves each value's mark from its previous position to the current one:

```cpp
        if (previous != 0) {
          for (int node = previous; node <= elementCount; node += node & -node) {
            tree[node] -= 1;
          }
        }
        for (int node = end; node <= elementCount; node += node & -node) {
          tree[node] += 1;
        }
```

Each general query is a difference of two prefix sums:

```cpp
          int total = 0;
          for (int node = end; node > 0; node -= node & -node) {
            total += tree[node];
          }
          for (int node = queryLeft[query] - 1; node > 0; node -= node & -node) {
            total -= tree[node];
          }
```

## Complexity

| phase | time | space |
|---|---|---|
| non-decreasing case | O(N + q) | O(N) |
| general case | O((N + q) log N) | O(N + q) |

| measure | Big O |
|---|---|
| time | O(N + q) when the array never decreases, O((N + q) log N) otherwise |
| space | O(N + q) |
