# ALIEN — Aliens at the train (SPOJ)

<https://www.spoj.com/problems/ALIEN/>

## Problem

A train has A stations with up to 100 people each. An alien boards at some station, always moves forward and wants to see at most B people while traveling as far as possible. Print the number of people seen and the number of stations passed.

| item | bound |
|---|---|
| stations A | up to 100000 |
| limit B | up to 10^7 |
| people per station | up to 100 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1
5 100
20 15 30 80 100
```

Output:

```
65 3
```

## Idea

Sliding window keeping the sum at most B. For each right end, shrink from the left while the sum exceeds B; the remaining window is the longest legal one ending there. Track the maximum length, and among equal lengths the smallest sum.

## Why It Works

1. With nonnegative counts, the longest legal window ending at right is unique: it is the one after shrinking.
2. Every legal window has length at most that, so the global maximum length is found.
3. Among windows of the best length, the leftmost ending version at each right holds the minimum sum, and the scan keeps the smallest.
4. The alien goes forward only, so a contiguous segment is exactly a legal trip.

| term | meaning |
|---|---|
| `sum` | people in the current window |
| `left`, `right` | window bounds |
| `bestSum`, `bestLength` | answer pair |

## Code

```cpp
      sum += people[right];
      while (sum > limit && left <= right) {
        sum -= people[left];
        left++;
      }
      const int length = right - left + 1;
      if (length > bestLength) {
        bestLength = length;
        bestSum = sum;
      } else if (length == bestLength && sum < bestSum) {
        bestSum = sum;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(A) | O(A) |

| measure | Big O |
|---|---|
| time | O(A) per case |
| space | O(A) |
