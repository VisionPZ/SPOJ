# NITK06 - Modify Sequence (SPOJ)

<https://www.spoj.com/problems/NITK06/>

## Problem

A sequence of non-negative integers can be modified by choosing `0 < i < n` and subtracting 1 from both `a[i]` and `a[i+1]`. Decide whether all values can become zero. T cases, N up to 10000, values up to 10^9.

| item | bound |
|---|---|
| cases T | up to 20 |
| N | up to 10000 |
| values | up to 10^9 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
2
1 2
2
2 2
```

Output:

```
NO
YES
```

## Idea

The first element can only be reduced together with the second, so it forces exactly `a[0]` operations on the pair (0,1). Then the second is forced by the third, and so on. If any value would go negative, or the last is not zero, it is impossible.

## Why It Works

1. `a[0]` has no other partner, so the number of operations on (0,1) is fixed.
2. After that, `a[1]` is fixed and forces the operations on (1,2), and so on by induction.
3. If a forced subtraction goes below zero, no sequence of operations can avoid it, and if the last element remains positive it can never be reduced.
4. If the pass succeeds, the forced operations themselves are a valid solution.

| term | meaning |
|---|---|
| `values` | the sequence, mutated in place |
| `possible` | decision flag |

## Code

```cpp
    for (int index = 0; index + 1 < count; index++) {
      if (values[index] > values[index + 1]) {
        possible = false;
        break;
      }
      values[index + 1] -= values[index];
    }
    if (possible && values[count - 1] != 0) possible = false;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N) per case |
| space | O(N) |
