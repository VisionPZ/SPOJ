# SUMFOUR — 4 values whose sum is 0 (SPOJ)

<https://www.spoj.com/problems/SUMFOUR/>

## Problem

Four lists of equal length are given. Count how many index quadruples pick one value from each list so the four values add to zero.

Input starts with `n`, then `n` lines of four integers. Output is the count.

| Constraint | Value |
|---|---|
| n | at most 4000 |
| Values | fit in 32-bit integers |
| Time limit | 3 s |
| Memory limit | 1536 MB |

Sample:

```text
3
1 1 -1 1
-1 1 -1 1
1 -1 1 -1
```

```text
5
```

## Idea

Split the four lists into two pairs. Build every sum of the first pair and every sum of the second pair, sort the second list, and for each first-pair sum binary-search how many second-pair sums are its negation. This turns a four-way loop into two two-way loops.

## Why It Works

1. Every quadruple has exactly one pair from the first two lists and one pair from the last two.
2. A quadruple sums to zero exactly when the two pair sums are negatives.
3. Sorting lets all equal negations be counted with two binary searches.
4. Each pair sum is visited once, so no quadruple is missed or double-counted.

| Term | Meaning |
|---|---|
| `leftSums` | all `a[i] + b[j]` |
| `rightSums` | all `c[i] + d[j]` |
| `upper_bound - lower_bound` | count of one target value |

## Code

Building both pair-sum lists:

```cpp
  for (int i = 0; i < n; ++i)
    for (int j = 0; j < n; ++j) {
      leftSums[count] = a[i] + b[j];
      rightSums[count] = c[i] + d[j];
      ++count;
    }
```

Counting the matching negations:

```cpp
  for (int i = 0; i < count; ++i) {
    int target = -leftSums[i];
    answer += upper_bound(rightSums, rightSums + count, target) - lower_bound(rightSums, rightSums + count, target);
  }
```

## Complexity

Time is O(n^2 log n) for sorting and searching. Space is O(n^2) for the pair sums. The naive four-loop version is O(n^4) and cannot finish at n = 4000.
