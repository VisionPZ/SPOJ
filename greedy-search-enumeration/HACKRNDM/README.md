# HACKRNDM — Hacking the Random Number Generator (SPOJ)

<https://www.spoj.com/problems/HACKRNDM/>

## Problem

Given n distinct integers and a value k, count the pairs whose absolute difference is exactly k.

| item | bound |
|---|---|
| n | up to 10^5 |
| k | at least 1 |
| values | signed 32-bit range |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
5 2
1 5 3 4 2
```

Output:

```
3
```

## Idea

Sort the values and sweep with two pointers: for each right end, advance the left pointer while the difference exceeds k, then count the pair when the difference equals k.

## Why It Works

1. After sorting, the difference grows with the left pointer for a fixed right end.
2. All values are distinct, so a difference equal to k occurs at most once per right end.
3. The left pointer only moves forward, so the sweep is linear after the sort.

| term | meaning |
|---|---|
| `values` | sorted input |
| `left` | smallest index with difference at most k |
| `pairCount` | number of exact-difference pairs |

## Code

```cpp
  std::sort(values.begin(), values.end());
  long long pairCount = 0;
  int left = 0;
  for (int right = 0; right < elementCount; right++) {
    while (left < right && static_cast<long long>(values[right]) - values[left] > target) {
      left++;
    }
    if (left < right && static_cast<long long>(values[right]) - values[left] == target) {
      pairCount++;
    }
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| sort | O(n log n) | O(n) |
| sweep | O(n) | O(1) |

| measure | Big O |
|---|---|
| time | O(n log n) |
| space | O(n) |
