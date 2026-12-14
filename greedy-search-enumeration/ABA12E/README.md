# ABA12E - K-th smallest contiguous sum (SPOJ)

<https://www.spoj.com/problems/ABA12E/>

## Problem

A line of N balloons (N up to 50000) carries non-negative point values (0 to 10^9). Every contiguous block is a possible shot, giving N(N+1)/2 contiguous sums with multiplicity. For each data set (N, k), output the k-th smallest of those sums. Data sets repeat until end of file.

| item | bound |
|---|---|
| N | 1 to 50000 |
| value | 0 to 10^9 |
| k | 1 to N(N+1)/2 |

Sample:

```
5 3
1 2 3 4 5
```

Output:

```
3
```

## Idea

All values are non-negative, so the number of contiguous sums `<= X` is monotone in X and can be counted in O(N) with a sliding window: for every right end, extend the window and count `right - left + 1` valid starts. Binary search the smallest X whose count reaches k; because sums are integers, that X is exactly the k-th smallest sum.

## Why It Works

1. With non-negative values, a window ending at `right` with sum above X can only be fixed by moving `left` forward, so the two-pointer scan counts every valid subarray exactly once.
2. `count(X)` is non-decreasing in X, so the predicate `count(X) >= k` is monotone and binary search finds its first true value.
3. The multiset of contiguous sums contains k values `<= X` iff `count(X) >= k`, hence the first X with `count(X) >= k` equals the k-th smallest sum.
4. All sums stay below 50000 * 10^9 = 5 * 10^13, which is exact in 64-bit arithmetic.

| term | meaning |
|---|---|
| `limit` | candidate sum X under test |
| `subarrays` | how many contiguous sums are `<= limit` |

## Code

```cpp
static long long countAtMost(long long limit) {
  long long subarrays = 0;
  long long windowSum = 0;
  int left = 0;
  for (int right = 0; right < balloonCount; right++) {
    windowSum += points[right];
    while (windowSum > limit) {
      windowSum -= points[left];
      left++;
    }
    subarrays += right - left + 1;
  }
  return subarrays;
}
```

```cpp
    long long low = 0;
    long long high = total;
    while (low < high) {
      long long middle = low + (high - low) / 2;
      if (countAtMost(middle) >= rank) {
        high = middle;
      } else {
        low = middle + 1;
      }
    }
    std::printf("%lld\n", low);
```

## Complexity

| phase | time | space |
|---|---|---|
| one count | O(N) | O(1) |
| one data set | O(N log(sum)) | O(N) |

| measure | Big O |
|---|---|
| time | O(N log(sum)) per data set |
| space | O(N) |
