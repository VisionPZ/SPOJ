# DIFERENC - Difference (SPOJ)

<https://www.spoj.com/problems/DIFERENC/>

## Problem

For a sequence of N positive integers, the value of a contiguous subsequence is its maximum minus its minimum. Sum that value over all contiguous subsequences.

| item | bound |
|---|---|
| N | 2 to 300000 |
| each element | 1 to 100000000 |
| answer | up to about 4.5e18, needs 64 bits |

Sample:

```
3
1
2
3
```

Output:

```
4
```

## Idea

Split the answer into two independent sums: the sum of the maxima of all subarrays minus the sum of the minima of all subarrays. Each element a[i] contributes to the maximum sum for exactly the subarrays where it is the leftmost occurrence of the maximum. Monotonic stacks give the nearest index to the left that is strictly greater, `previousGreater`, and the nearest index to the right that is greater or equal, `nextGreaterEqual`; the number of such subarrays is `(i - previousGreater[i]) * (nextGreaterEqual[i] - i)`. The same pass pattern with strict/non-strict comparisons swapped counts the minimum at its leftmost occurrence, and the answer is the difference of the two totals.

## Why It Works

1. Every subarray has exactly one leftmost maximum, so attributing each subarray to it partitions the subarrays.
2. For a[i] to be that leftmost maximum, the subarray must start after the previous strictly greater element and end before the next greater-or-equal element, giving `(i - previousGreater[i]) * (nextGreaterEqual[i] - i)` choices.
3. Using a strict comparison on the left and a non-strict one on the right is what makes equal values belong to the leftmost occurrence only.
4. The identical argument with the comparisons reversed attributes every subarray's leftmost minimum.
5. Subtracting the two sums leaves the sum of maximum minus minimum over all subarrays, and unsigned 64-bit arithmetic holds the worst case of about 4.5e18.

| term | meaning |
|---|---|
| `sumMaximum` | total of subarray maxima |
| `sumMinimum` | total of subarray minima |

## Code

```cpp
        while (top > 0 && values[stack[top - 1]] <= values[i]) --top;
        previousGreater[i] = top > 0 ? stack[top - 1] : -1;
```

```cpp
        sumMaximum += value * static_cast<unsigned long long>(i - previousGreater[i]) *
                      static_cast<unsigned long long>(nextGreaterEqual[i] - i);
```

```cpp
    std::printf("%llu\n", sumMaximum - sumMinimum);
```

## Complexity

| phase | time | space |
|---|---|---|
| four stack passes | O(N) | O(N) |
| contribution sum | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | linear in N |
| space | O(N) for the array and the stacks |
