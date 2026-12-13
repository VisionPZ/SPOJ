# RMID - Running Median (SPOJ)

<https://www.spoj.com/problems/RMID/>

## Problem

Many test cases read until EOF. Each test case is a non-decreasing stream of positive integers with `-1` queries, ended by `0`; a query prints the current median, taking the smaller middle element for an even count, and removes it. An empty line follows each test case.

| item | bound |
|---|---|
| inserts per case | up to 100000 |
| queries per case | up to 100000, list never empty |
| values | signed 32-bit |

Sample:

```
1
2
3
4
-1
-1
5
6
7
-1
0

2
3
-1
0
```

Output:

```
2
3
5

2
```

## Idea

Keep the smaller half in a max-heap `lower` and the larger half in a min-heap `upper`, with `lower` holding the extra element. `lower.top()` is then the median, smaller middle included, and a query prints and removes it before one rebalance step.

## Why It Works

1. A value joins `lower` only when it does not exceed `lower.top()`, so every element of `lower` stays at most every element of `upper`.
2. The invariant `lower.size() == upper.size()` or `lower.size() == upper.size() + 1` puts the smaller middle element on top of `lower` for both parities.
3. Removing the median leaves at most one element of imbalance, repaired by one move from `upper`.
4. Each token touches at most one heap top, so a case costs O(log n) per insert and query.

| term | meaning |
|---|---|
| `lower` | max-heap with the smaller half, top is the median |
| `upper` | min-heap with the larger half |

## Code

Insert and restore the size invariant:

```cpp
      if (lower.empty() || value <= lower.top()) {
        lower.push(value);
      } else {
        upper.push(value);
      }
      if (lower.size() > upper.size() + 1) {
        upper.push(lower.top());
        lower.pop();
      } else if (upper.size() > lower.size()) {
        lower.push(upper.top());
        upper.pop();
      }
```

Query the median and repair the halves:

```cpp
      std::printf("%d\n", lower.top());
      lower.pop();
      if (upper.size() > lower.size()) {
        lower.push(upper.top());
        upper.pop();
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| insert | O(log n) | O(n) |
| query | O(log n) | O(n) |

| measure | Big O |
|---|---|
| time | O((inserts + queries) log n) per case |
| space | O(n) |
