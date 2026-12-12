# JNEXT - Next Number (SPOJ)

<https://www.spoj.com/problems/JNEXT/>

## Problem

Given a number as a sequence of decimal digits, find the smallest larger number that uses exactly the same digits. Print `-1` when no larger arrangement exists.

Input: `t` test cases. Each case gives `n`, then `n` digits separated by spaces.

Output: one line per case, the next greater number without spaces, or `-1`.

| item | bound |
|---|---|
| test cases `t` | 1 to 100 |
| digits `n` | 1 to 1000000 |
| time limit | 1.297 s |
| memory limit | 1536 MB |

Sample:

```
2
5
1 5 4 8 3
10
1 4 7 4 5 8 4 1 2 6
```

Output:

```
15834
1474584162
```

## Idea

Think of the digits as a row of numbered tiles. To get the next larger arrangement, find the rightmost tile that can grow, then put the smallest bigger tile there and sort the rest ascending.

That is the standard next-permutation algorithm, O(n) per case. A brute-force search over all permutations would be O(n!).

## Why It Works

1. Scan from the right while digits do not decrease. The suffix is non-increasing, so no arrangement of it alone can be larger.
2. The first digit left of that suffix (the pivot) is smaller than one of its own suffix digits, so swapping it with the smallest larger suffix digit gives the next prefix.
3. After the swap, reversing the suffix makes it ascending, which is the smallest arrangement for that prefix.
4. If no pivot exists the digits are fully non-increasing, so `-1` is the only answer.

| term | meaning |
|---|---|
| `pivot` | rightmost index with a larger digit to its right |
| `swapIndex` | rightmost digit greater than `digits[pivot]` |
| `digitCount` | `n`, the number of digits |

Worked example with `1 5 4 8 3`: the suffix `8 3` is non-increasing, so `4` is the pivot. The smallest larger suffix digit is `8`. Swap and reverse: `1 5 8 3 4`.

## Code

The right-to-left scan that finds the pivot:

```cpp
    int pivot = digitCount - 2;
    while (pivot >= 0 && digits[pivot] >= digits[pivot + 1]) pivot--;
```

The swap with the smallest larger digit, then the suffix reversal:

```cpp
    int swapIndex = digitCount - 1;
    while (digits[swapIndex] <= digits[pivot]) swapIndex--;
    std::swap(digits[pivot], digits[swapIndex]);
    std::reverse(digits + pivot + 1, digits + digitCount);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n) | O(n) |
| all cases | O(sum of n) | O(max n) |

Big O: time O(n) per case, space O(n) for the digit array.
