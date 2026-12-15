# SPCJ - Gopu and Create Collections Part Two (SPOJ)

<https://www.spoj.com/problems/SPCJ/>

## Problem

Given n numbers, form as many collections of exactly two numbers as possible. A pair a ≤ b may be collected only when b = 2a or b = 2a+1, and every occurrence is used at most once.

| item | bound |
|---|---|
| cases T | sum of n over all tests at most 10^6 |
| n per test | 1 to 100000 |
| values | 1 to 10^18 |

Sample:

```
4
2
1 2
3
1 2 4
4
1 2 4 8
2
4 4
```

Output:

```
1
1
2
0
```

## Idea

Treat every value x as a node whose children are 2x and 2x+1: the allowed pairs are exactly the parent-child edges of a binary tree, and equal values never pair with each other. Sorting the values descending processes children before parents, so a single sweep can match greedily from the leaves upward.

## Why It Works

1. Every legal pair is an edge between x and 2x or 2x+1, and each value has at most one parent, so the graph on the distinct values is a forest.
2. A leftover occurrence of a child can only ever be paired with its unique parent; if the parent does not take it, it is wasted.
3. Matching the parent with leftover children first therefore never lowers the total: the parent still has its own parent as an alternative, while the child has none.
4. Each value is handled once, and its leftover count is the only state its parent needs, which yields a maximum matching.

| term | meaning |
|---|---|
| `groups` | distinct values with their counts, sorted descending |
| `leftover` | occurrences of a value still free after its subtree is matched |

## Code

```cpp
      long long matched = count < available ? count : available;
      pairs += matched;
      leftover[index] = count - matched;
```

```cpp
        while (low < high) {
          size_t middle = low + (high - low) / 2;
          if (groups[middle].first > child) {
            low = middle + 1;
          } else {
            high = middle;
          }
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test | O(n log n) | O(n) |

| measure | Big O |
|---|---|
| time | sorting dominates, O(n log n) per test |
| space | O(n) for the values, groups and leftovers |
