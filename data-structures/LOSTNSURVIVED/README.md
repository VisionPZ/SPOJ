# LOSTNSURVIVED - Lost and survived (SPOJ)

<https://www.spoj.com/problems/LOSTNSURVIVED/>

## Problem

N survivors start in their own groups. Each of Q queries unites the groups of two survivors, and after every query we print the largest group size minus the smallest group size (0 when only one group remains).

| item | bound |
|---|---|
| survivors N | 1 to 100000 |
| queries Q | 1 to 100000 |
| survivor ids | 1 to N |

Sample input:

```
5 3
1 2
2 3
5 4
```

Sample output:

```
1
2
1
```

## Idea

Keep the groups in a disjoint set where each root stores the size of its group, and keep a `std::multiset` with one entry per current group. Merging two groups removes their two sizes from the multiset and inserts the sum. The answer after every query is the largest multiset entry minus the smallest.

## Why It Works

1. Groups are exactly the connected components of the friendship graph, and union-find maintains them under merging.
2. The multiset holds exactly one entry per component, so its maximum is the largest group and its minimum is the smallest group.
3. Removing a size through an iterator deletes a single occurrence, so other groups of the same size stay represented.
4. If the two survivors already share a root, nothing is merged and the current answer is printed again.
5. When a single group remains, minimum and maximum coincide, so the difference printed is 0 as the statement requires.

```cpp
    while (parent_[node] != node) {
      parent_[node] = parent_[parent_[node]];
      node = parent_[node];
    }
```

## Code

```cpp
      sizes.erase(sizes.find(firstSize));
      sizes.erase(sizes.find(secondSize));
      sizes.insert(firstSize + secondSize);
```

```cpp
    printf("%d\n", *sizes.rbegin() - *sizes.begin());
```

## Complexity

| phase | time | space |
|---|---|---|
| one query | O(log N) amortized | O(N) |
| all queries | O((N + Q) log N) | O(N) |

| measure | Big O |
|---|---|
| time | near linear, logarithmic factor from the multiset |
| space | O(N) for the disjoint set and the size multiset |
