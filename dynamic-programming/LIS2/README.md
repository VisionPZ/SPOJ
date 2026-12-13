# LIS2 - Longest Increasing Subsequence 2 (SPOJ)

<https://www.spoj.com/problems/LIS2/>

## Problem

Given N pairs of integers in input order, find the longest subsequence whose pairs strictly increase in both coordinates.

A pair (x1, y1) is less than (x2, y2) when x1 < x2 and y1 < y2. A subsequence keeps the input order, so a pair can only extend an earlier pair.

| item | bound |
|---|---|
| N | 2 to 100000 |
| x and y | -10^9 to 10^9 |

Sample input:

```
8
1 3
3 2
1 1
4 5
6 3
9 9
8 7
7 6
```

Sample output:

```
3
```

The best subsequence has length 3, for example (1, 1), (4, 5), (9, 9).

## Idea

This is a longest chain in three dimensions: index, x and y all increase. Sorting by x alone loses the index rule: the sample contains the value chain (1, 1), (3, 2), (4, 5), (9, 9), but (3, 2) appears before (1, 1) in the input, so the answer is 3. Keep the index order inside a divide-and-conquer: split by index, solve the left half, sweep the left half against the right half by x with a Fenwick tree over compressed y, then solve the right half.

The input loop repeats until end of file, so several datasets in one file print one answer each.

## Why It Works

1. Each pair i has dp[i] = 1 + max dp[j] over j < i with x_j < x_i and y_j < y_i.
2. The recursion splits by index, so every pair j < i meets at exactly one node, with j in the left half and i in the right half.
3. At that node the left pairs are sorted by x and inserted only while x_j < x_i, so strict x holds.
4. The Fenwick tree keeps the best dp per y rank, and the query stops at rank of y_i minus 1, so strict y holds.
5. Left dp values are final before the transfer, and the right half recurses after it, so each dp value is final when its half is done.

| term | meaning |
|---|---|
| dp[i] | longest chain ending at pair i |
| rank | position of a y value in the sorted unique list |

## Code

Fenwick tree for prefix maxima, with a rollback list so each merge starts empty:

```cpp
  void raise(int position, int value) {
    int limit = static_cast<int>(tree_.size());
    for (int index = position; index < limit; index += index & -index) {
      if (tree_[index] == 0) {
        touched_.push_back(index);
      }
      if (value > tree_[index]) {
        tree_[index] = value;
      }
    }
  }
```

Cross-half transfer: insert left points while their x is smaller, query below the target y.

```cpp
    std::size_t leftCursor = 0;
    for (int rightIndex : rightOrder) {
      Point& target = points_[rightIndex];
      while (leftCursor < leftOrder.size() &&
             points_[leftOrder[leftCursor]].x < target.x) {
        const Point& source = points_[leftOrder[leftCursor]];
        fenwick_.raise(source.y, source.dp);
        leftCursor++;
      }
      int best = fenwick_.prefixMax(target.y - 1);
      if (best + 1 > target.dp) {
        target.dp = best + 1;
      }
    }
```

Recursion order: left half, transfer, right half.

```cpp
    fenwick_.reset();
    solve(middle, right);
```

## Complexity

| phase | time | space |
|---|---|---|
| one divide level | O(N log N) | O(N) |
| all levels | O(N log^2 N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N log^2 N) |
| space | O(N) |

N is 100000, so the worst case is a few tens of millions of operations.
