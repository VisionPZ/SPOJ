# RATING - Rating (SPOJ)

<https://www.spoj.com/problems/RATING/>

## Problem

Each coder has an Open rating and a High School rating. Coder i is better than coder j when both ratings of i are at least those of j and at least one of the two is strictly greater. For every coder, count the coders they are better than.

Input: one line with N, then N lines with the pair `A_i H_i`. Output: N lines, the count for coder 1 to coder N in input order.

| item | bound |
|---|---|
| coders N | 1 to 300000 |
| Open rating A | 1 to 100000 |
| High School rating H | 1 to 100000 |
| time limit | 1 s (the page shows 1s-1.846s) |
| source limit | 50000 B |
| memory limit | 1536 MB |

The 300000 coders and the 100000 rating values drive the design.

Sample:

```
8
1798 1832
862 700
1075 1089
1568 1557
2575 1984
1033 950
1656 1649
1014 1473
```

Output:

```
6
0
2
4
7
1
5
1
```

## Idea

Picture every coder as a point on a grid, Open rating across and High School rating up. Coder i is better than exactly the points in the rectangle below and left of i, minus the points sitting exactly on i.

Sort the coders by `(A, H)` and sweep that order with a Fenwick tree over H. For each group of coders sharing one A, ask the tree how many earlier coders have `H <= H_i`, add the group members with a strictly smaller H, then insert the whole group. Each query and insert costs O(log 100000), so the whole run is O(N log N); the naive pair check is O(N²), which is 4.5 × 10^10 comparisons at the limit.

## Why It Works

1. For a pair with both ratings of j at most those of i, i is better exactly when one rating is strict, so counting dominated pairs and dropping exact ties is enough.
2. After sorting by A, every coder already in the tree has `A <= A_i`.
3. The Fenwick prefix count up to `H_i` therefore returns the coders with `A <= A_i` and `H <= H_i` that were inserted.
4. Coders with equal A are queried before any of them is inserted, so they never count each other on A alone.
5. Inside a group the H values are sorted, and `runStart` marks the first coder of the current H run, so coders with an identical `(A, H)` pair add nothing.

| term | meaning |
|---|---|
| `fenwick[position]` | number of inserted coders in a rating block |
| `countUpTo(H)` | inserted coders with High School rating at most H |
| `runStart - groupStart` | group members with a strictly smaller H |
| `answers[originalIndex]` | the count for one coder |

Worked example: coder 4 has `(1568, 1557)`. The coders with `A <= 1568` are `(862, 700)`, `(1014, 1473)`, `(1033, 950)`, `(1075, 1089)` and coder 4 itself. All four have `H <= 1557`, so the answer is 4, matching the sample.

## Code

Fenwick prefix query, one O(log R) walk per coder:

```cpp
int countUpTo(int rating) {
  int total = 0;
  for (int position = rating; position > 0; position -= position & -position) {
    total += fenwick[position];
  }
  return total;
}
```

Group sweep: query first, count smaller H inside the group, insert after:

```cpp
    int runStart = groupStart;
    for (int position = groupStart; position < groupEnd; position++) {
      if (position > groupStart &&
          coders[position].highRating != coders[position - 1].highRating) {
        runStart = position;
      }
      answers[coders[position].originalIndex] =
          countUpTo(coders[position].highRating) + (runStart - groupStart);
    }
    for (int position = groupStart; position < groupEnd; position++) {
      addRating(coders[position].highRating);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| read and store | O(N) | O(N) |
| sort by `(A, H)` | O(N log N) | O(N) |
| sweep with Fenwick tree | O(N log N) | O(N + R) |
| write answers | O(N) | O(N) |

R is the rating range, 100000.

| measure | Big O |
|---|---|
| time | O(N log N) |
| space | O(N + R) |

The naive form compares every pair, O(N²) time, which is too slow at 300000 coders.
