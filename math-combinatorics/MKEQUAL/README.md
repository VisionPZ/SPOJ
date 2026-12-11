# MKEQUAL - Make it equal (SPOJ)

<https://www.spoj.com/problems/MKEQUAL/>

## Problem

An array of N elements (N up to 100000) allows moves that increment one index and decrement another. What is the maximum number of elements that can be made equal?

| item | bound |
|---|---|
| cases T | up to 100 |
| N | up to 100000 |
| values | 0 to 100000 |

Sample:

```
1
4
1 2 3 4
```

Output:

```
3
```

## Idea

The total sum never changes, so all N elements can be equal only when N divides the sum. Otherwise N-1 can always be equalized, by making them `floor(sum/N)` and leaving the remainder on the last element.

## Why It Works

1. A move preserves the total, so an all-equal array must consist of `sum/N` repeated N times.
2. Transfers can realize any integer array with the same total, so that goal is reachable exactly when N divides the sum.
3. If not, set N-1 elements to `floor(sum/N)`; the last one holds the leftover remainder and is non-negative.
4. More than N-1 equal elements would mean N equal elements, which is impossible in that case.

| term | meaning |
|---|---|
| `total` | sum of the array |
| `elementCount` | N |

## Code

```cpp
    std::printf("%d\n", total % elementCount == 0 ? elementCount : elementCount - 1);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1) |
