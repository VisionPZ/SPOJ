# TUG - Tug of war (SPOJ)

<https://www.spoj.com/problems/TUG/>

## Problem

Given N people with strengths between 1 and 99, decide whether some of them can be split into two non-empty teams of equal total strength.

| item | bound |
|---|---|
| cases T | up to 200 |
| N | up to 100000 |
| strength | 1 to 99 |

Sample:

```
2
4
10 20 30 40
3
10 18 15
```

Output:

```
YES
NO
```

## Idea

Two teams of equal strength are two disjoint non-empty subsets with equal sum. Two distinct subsets with equal sum always produce such teams after removing their common part, so the question is whether any two subsets share a sum. There are 2^N subsets but at most 99N+1 sums, so N >= 10 forces a collision. For N <= 9, enumerate all 2^N subset sums with a boolean table and answer YES on the first repeated sum.

## Why It Works

1. If two distinct subsets X and Y have equal sums, then X minus Y and Y minus X are disjoint, have equal sums, and both are non-empty: if X were contained in Y, the remaining set Y minus X would be non-empty with sum zero although every strength is positive.
2. Conversely, two disjoint teams of equal strength are two distinct subsets with equal sum.
3. For N >= 10, 2^N > 99N + 1 (1024 > 991 already at N = 10), so two subsets must share a sum.
4. For N <= 9, the table marks every reachable sum; a sum reached twice yields the two subsets, and no repeat means no equal teams exist.

## Code

```cpp
    bool possible = people >= 10;
```

```cpp
    if (seen[static_cast<size_t>(sum)]) return true;
    seen[static_cast<size_t>(sum)] = 1;
```

## Complexity

| phase | time | space |
|---|---|---|
| reading | O(input size) | O(1) |
| N <= 9 check | O(2^N * N) | O(99N) |

| measure | Big O |
|---|---|
| time | linear in the input, exponential only below N = 10 |
| space | O(1) beyond the fixed read buffer and the small table |
