# BRIDGE - Bridges (SPOJ)

<https://www.spoj.com/problems/BRIDGE/>

## Problem

n end points are identified in order on each bank of a canyon. Bridge i must join point i of the first bank to point i of the second bank. Two bridges cut when they share exactly one common point that is not an end point. Maximise the number of bridges that pairwise do not cut, over t test cases.

| item | bound |
|---|---|
| cases t | up to 50 |
| points per bank n | up to 1000 |
| coordinates | -1000 to 1000 |

Sample:

```
3
4
2 5 8 10
6 4 1 2
3
5 3 10
6 4 1
6
1 2 3 4 5 6
3 4 5 6 1 2
```

Output:

```
2
2
4
```

## Idea

Every bridge is a pair `(x, y)` of one coordinate per bank. Two bridges cut exactly when the orders of their endpoints disagree on the two banks, that is `(x_i - x_j) * (y_i - y_j) < 0`; equal coordinates are allowed because a shared end point is not a cut. A non-cutting set is therefore a chain in the product order, so sorting the pairs and taking the longest non-decreasing subsequence of second coordinates gives the answer.

## Why It Works

1. Segments with endpoints on two parallel lines cross in their interior exactly when one segment starts left and ends right of the other, which is the sign test above.
2. When `x_i == x_j` or `y_i == y_j` the only common point is an end point, so the comparison must be non-strict.
3. Sorting the pairs lexicographically puts every chain in increasing index order, so a chain is exactly a non-decreasing subsequence of the second coordinates.
4. Patience sorting keeps the smallest tail for each subsequence length; `std::upper_bound` (not `lower_bound`) is what lets an equal value extend the subsequence.

| term | meaning |
|---|---|
| `bridges` | the n pairs, sorted |
| `tails` | smallest tail of each non-decreasing subsequence length |

## Code

```cpp
    std::sort(bridges.begin(), bridges.end());
    std::vector<int> tails;
    for (const auto& bridge : bridges) {
      auto slot = std::upper_bound(tails.begin(), tails.end(), bridge.second);
```

```cpp
    std::vector<std::pair<int, int>> bridges(pointCount);
    for (int index = 0; index < pointCount; index++) {
      int secondSide;
      if (std::scanf("%d", &secondSide) != 1) return 0;
      bridges[index] = {firstSide[index], secondSide};
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n log n) | O(n) |
| whole input | O(t n log n) | O(n) |

| measure | Big O |
|---|---|
| time | n log n per test case |
| space | linear in n |
