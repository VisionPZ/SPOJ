# DIVREL - Divisibility relation (SPOJ)

<https://www.spoj.com/problems/DIVREL/>

## Problem

Given n positive integers, select the maximum number of them so that no two selected numbers a, b have a divisible by b. Output the count and the selected numbers.

| item | bound |
|---|---|
| n | 1 to 200 |
| ai | 1 to 10^9 |

Sample:

```
8
1 2 3 5 6 8 7 9
```

Output:

```
5
5 6 8 7 9
```

## Idea

Order the values and read "a divides b" as a partial order. A valid selection is exactly an antichain, so by Dilworth's theorem its maximum size is n minus the maximum matching of the bipartite graph that joins position i to position j whenever i < j and a[i] divides a[j]. The selected set is recovered from the minimum vertex cover that König's construction builds from the matching.

## Why It Works

1. Sorting gives every pair a direction: i divides j only when i comes first, and equal values still form a chain because the later copy is a multiple of the earlier one.
2. Chains are sets where every pair is comparable, so a cover by k chains leaves at most one element of each chain in any antichain.
3. Dilworth's theorem states that the minimum chain cover equals the maximum antichain, and a chain cover of size n - |M| is read directly from a matching M.
4. König's theorem turns a maximum matching into a minimum vertex cover C of the same size, and the set {i : left i and right i both outside C} is an antichain of size n - |M|.
5. The alternating search from unmatched left vertices produces that cover: with Z the reachable vertices, C = (L \ Z) ∪ (R ∩ Z), so reachable left vertices are outside C and reachable right vertices are inside C.

| term | meaning |
|---|---|
| `edges[i]` | positions j whose value is a multiple of `value[i]` |
| `matchRight[j]` | left position matched to right position j |
| `reachLeft`, `reachRight` | alternating reachability used for the cover |

## Code

```cpp
      if (value[j] % value[i] == 0) edges[i].push_back(j);
```

```cpp
      if (matchRight[right] == -1 || augment(matchRight[right])) {
```

```cpp
    if (reachLeft[i] && !reachRight[i]) answer.push_back(value[i]);
```

## Complexity

| phase | time | space |
|---|---|---|
| building the graph | O(n^2) | O(n^2) |
| matching (Kuhn) | O(n * E) | O(n + E) |
| cover and extraction | O(n + E) | O(n) |

| measure | Big O |
|---|---|
| time | O(n^3) worst case |
| space | O(n^2) |
