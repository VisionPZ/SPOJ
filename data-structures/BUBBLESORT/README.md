# BUBBLESORT - Bubble Sort (SPOJ)

<https://www.spoj.com/problems/BUBBLESORT/>

## Problem

Bubble Sort performs one swap for every adjacent out-of-order pair, so the requested swap count is the number of inversions of the array: pairs `i < j` with `A[i] > A[j]`. Each test case must be answered as `Case X: Y` with Y modulo 10000007.

| item | bound |
|---|---|
| cases T | up to 100 |
| N | up to 10000 |
| values | signed 32-bit integers |
| time limit | 0.5 s |
| source limit | 50000 B |

Sample:

```
1
4
3 2 1 4
```

Output:

```
Case 1: 3
```

## Idea

Count inversions with merge sort. Recursively count the inversions inside each half, then count the cross inversions while merging: when an element from the right half is emitted, it is smaller than every remaining element of the sorted left half, and each such pair is one inversion. Print the exact 64-bit total modulo 10000007.

## Why It Works

1. Bubble sort swaps exactly the adjacent pairs that are out of order, and one swap removes exactly one inversion, so the number of swaps equals the inversion count.
2. Both halves are sorted when merged, so `values[right] < values[left]` means `values[right]` is smaller than all `middle - left` remaining left elements; adding that amount counts every cross inversion once.
3. Every pair `i < j` is counted at the single merge where the two elements first fall into different halves, so no pair is missed or counted twice.
4. At most `N*(N-1)/2 = 49995000` inversions per case fit in 64 bits, so the exact count is reduced modulo 10000007 only at output.

| term | meaning |
|---|---|
| `total` | exact inversion count of the current range |
| `middle - left` | left elements still unmerged, all greater than the emitted right element |

## Code

```cpp
    int middle = low + (high - low) / 2;
    long long total = countInversions(values, buffer, low, middle) +
                      countInversions(values, buffer, middle, high);
```

```cpp
    while (left < middle && right < high) {
        if (values[left] <= values[right]) {
            buffer[out++] = values[left++];
        } else {
            buffer[out++] = values[right++];
            total += middle - left;
        }
    }
```

```cpp
        long long swaps = countInversions(values, buffer, 0, size);
        std::printf("Case %d: %lld\n", test, swaps % MODULO);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N log N) | O(N) |
| all cases | O(sum of N log N) | O(max N) |

| measure | Big O |
|---|---|
| time | O(N log N) per case |
| space | O(N) |
