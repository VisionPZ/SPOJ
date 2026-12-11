# OPCPIZZA - Pizza (SPOJ)

<https://www.spoj.com/problems/OPCPIZZA/>

## Problem

For each case of n friends with distinct amounts of money (possibly negative) and a pizza price m, count the unordered pairs whose money sums exactly to m.

| item | bound |
|---|---|
| cases t | up to 100 |
| friends n | up to 100000 |
| values | within 32-bit int |

Sample:

```
2
4 12
9 -3 4 3
5 -9
-7 3 -2 8 7
```

Output:

```
1
1
```

## Idea

Sort the amounts and use two pointers: when the sum equals m count the pair and move both, when it is smaller move the left pointer up, otherwise move the right pointer down.

## Why It Works

1. In sorted order the sum of the two ends is monotone in each pointer.
2. Equal sums are found exactly once because all values are distinct.
3. Moving the pointer that keeps the sum below or above m never skips a valid pair.
4. Sums are compared in 64 bits so extreme values cannot overflow.

| term | meaning |
|---|---|
| `money` | sorted amounts |
| `left`, `right` | pointers |
| `pairs` | answer |

## Code

```cpp
    while (left < right) {
      const long long sum = static_cast<long long>(money[left]) + money[right];
      if (sum == target) {
        pairs++;
        left++;
        right--;
      } else if (sum < target) {
        left++;
      } else {
        right--;
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n log n) | O(n) |

| measure | Big O |
|---|---|
| time | O(n log n) per case |
| space | O(n) |
