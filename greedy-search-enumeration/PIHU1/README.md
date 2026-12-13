# PIHU1 - Love Story 1 (SPOJ)

<https://www.spoj.com/problems/PIHU1/>

## Problem

Given N integers and a target P, decide whether three positions with distinct indices hold values summing to P. Print YES or NO for each test case.

Input starts with the test count T. Each case gives N, then N values, then P. Output one word per case.

| item | bound |
|---|---|
| tests T | 1 to 15 |
| array size N | 3 to 1000 |
| each value | 1 to 1000000000 |
| target P | 1 to 3000000000 |
| time limit | 100 ms |
| memory limit | 1536 MB |

The three positions must be distinct; equal values at different positions count as different elements.

Sample input:

```
1
3
1 2 3
6
```

Sample output:

```
YES
```

## Idea

Sort the values, then squeeze a pair of pointers around every fixed first value, like closing two hands toward each other on a sorted row.

The algorithm is sort plus a two-pointer scan, O(N²) per case after the O(N log N) sort. Trying every triple costs O(N³), which is 10⁹ operations at N = 1000 and too slow for 15 cases under the 100 ms limit.

Sorting puts the smallest values left and the largest right. Fix the first position, then search the sorted suffix with one pointer at each end: a sum below P can only grow by moving the left pointer up, and a sum above P can only shrink by moving the right pointer down. Every scan stops when the two pointers meet.

## Why It Works

1. Moving the left pointer up increases the sum; moving the right pointer down decreases it.
2. For a fixed first value, the pair search covers every pair of the suffix: each step discards only pairs that cannot reach P.
3. A discarded pair is safe: if `a[left] + a[right] < P - a[first]`, every partner of `a[left]` is at most `a[right]`, so no pair with `a[left]` reaches the target.
4. The mirror argument holds when the sum is too large.
5. The pointers start at distinct indices and never cross, so the triple always uses three distinct positions.
6. Finding an exact sum proves YES; exhausting every first value proves NO.

| term | meaning |
|---|---|
| `values` | sorted array for one case |
| `target` | P, held in a 64-bit integer |
| `first` | fixed first position |
| `left` | lower end of the pair window |
| `right` | upper end of the pair window |

A script checked the sample: the sorted values are `1 2 3`, and `1 + 2 + 3 = 6`, so the answer is YES.

Sums reach `3 × 10^9`, above the 32-bit signed range, so the additions happen in 64-bit integers.

## Code

**Input.** Every read is checked, and P is read into a 64-bit integer.

```cpp
    std::vector<int> values(elementCount);
    for (int index = 0; index < elementCount; index++) {
      if (std::scanf("%d", &values[index]) != 1) return 0;
    }
    long long target;
    if (std::scanf("%lld", &target) != 1) return 0;
```

**Bounds and duplicate pruning.** These lines skip work that cannot contain an answer.

```cpp
      if (first > 0 && values[first] == values[first - 1]) continue;
      if (static_cast<long long>(values[first]) + values[first + 1] + values[first + 2] > target) break;
      if (static_cast<long long>(values[first]) + values[elementCount - 2] + values[elementCount - 1] < target) continue;
```

**Two-pointer scan.** Each first position starts a fresh shrinking window.

```cpp
      int left = first + 1;
      int right = elementCount - 1;
      while (left < right) {
        long long sum = static_cast<long long>(values[first]) + values[left] + values[right];
        if (sum == target) {
          found = true;
          break;
        }
        if (sum < target) {
          left++;
        } else {
          right--;
        }
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| input | O(N) per case | O(N) |
| sort | O(N log N) per case | O(N) |
| two-pointer scan | O(N²) per case | O(1) |

| measure | Big O |
|---|---|
| time | O(T · N²) |
| space | O(N) |

The duplicate skip and the two bounds checks only remove scans, so the worst case stays O(N²) per case.
