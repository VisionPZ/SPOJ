# SUBSUMS — Subset Sums (SPOJ)

<https://www.spoj.com/problems/SUBSUMS/>

## Problem

Given N up to 34 numbers with absolute value up to 2*10^7, count the subsets (including the empty one) whose sum lies between A and B, both up to 5*10^8 in absolute value.

| item | bound |
|---|---|
| N | 1 to 34 |
| values | -2*10^7 to 2*10^7 |
| A, B | -5*10^8 to 5*10^8 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3 -1 2
1
-2
3
```

Output:

```
5
```

## Idea

Meet in the middle: split the numbers into two halves of at most 17, enumerate all subset sums of each (at most 131072), sort the first list, and for each sum of the second count how many first sums fall in `[A - s, B - s]` with binary search.

## Why It Works

1. Every subset is a pair (subset of the first half, subset of the second), so the sums pair up exactly.
2. Sorting the first list turns the range count for a fixed second sum into two binary searches.
3. The count is accumulated in a 64-bit integer because it can reach 2^34.
4. Enumerating 2^17 per half is about 131072, far below 2^34 total subsets.

| term | meaning |
|---|---|
| `firstSums` | sorted subset sums of the first half |
| `secondSums` | subset sums of the second half |
| `answer` | number of pairs in range |

## Code

```cpp
  std::sort(firstSums.begin(), firstSums.end());
  long long answer = 0;
  for (const long long sum : secondSums) {
    answer += std::upper_bound(firstSums.begin(), firstSums.end(), high - sum) -
              std::lower_bound(firstSums.begin(), firstSums.end(), low - sum);
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| enumeration | O(2^(N/2)) | O(2^(N/2)) |
| counting | O(2^(N/2) log 2^(N/2)) | O(2^(N/2)) |

| measure | Big O |
|---|---|
| time | O(2^(N/2) log 2^(N/2)) |
| space | O(2^(N/2)) |
