# RAINBOW - Rainbow (SPOJ)

<https://www.spoj.com/problems/RAINBOW/>

## Problem

A family rides the Rainbow. Person `i` joins only if everyone `i` likes and everyone who likes `i` joins too. Each person has a weight; the ride bears at most `C` kilograms. What is the largest number of people that can ride?

| item | bound |
|---|---|
| test cases | at most 50 |
| n | 1 to 1000 |
| C | 0 to 1000 |
| weight | 1 to 200 |

Sample:

```
5 200
50 50 50 50 50
1 2
1 3
0
1 5
1 4

3 200
100 100 100
1 2
1 3
1 1

0 0
```

Output:

```
3
0
```

## Idea

The join rule is symmetric: for every like edge `u -> v`, `u` and `v` must have the same decision. So the people who ride form a union of weakly connected components of the like graph. Each component is one item with `weight = sum of weights` and `value = size`; pick items with total weight at most `C` maximizing total value, a 0/1 knapsack over capacity `C`.

## Why It Works

1. If `u` rides and `u` likes `v`, the rule forces `v` to ride; if `v` rides and `u` likes `v`, the rule forces `u` to ride. Both endpoints of any like edge always share the same decision.
2. Sharing a decision along every edge is exactly being constant on each weakly connected component, so any feasible set is a union of whole components.
3. Any union of whole components is feasible: every liked person and every liker of a riding person lies in the same component, hence also rides.
4. Component weight is at most 200000 and capacity at most 1000, so the knapsack table is small and exact in `int`.

| term | meaning |
|---|---|
| `parent` | disjoint-set parent of a person |
| `componentWeight` | total weight of one component |
| `best[cap]` | most people ridable with total weight exactly `cap` |

## Code

```cpp
static int findRoot(int node) {
  while (parent[node] != node) {
    parent[node] = parent[parent[node]];
    node = parent[node];
  }
  return node;
}
```

```cpp
      for (int cap = capacity; cap >= w; cap--) {
        if (best[cap - w] >= 0 && best[cap - w] + s > best[cap]) {
          best[cap] = best[cap - w] + s;
        }
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| union of likes | O(total likes · α(n)) | O(n) |
| knapsack | O(n · C) | O(C) |

| measure | Big O |
|---|---|
| time | O(n · C) per test case |
| space | O(n + C) |
