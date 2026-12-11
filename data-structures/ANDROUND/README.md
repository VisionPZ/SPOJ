# ANDROUND - AND Round (SPOJ)

<https://www.spoj.com/problems/ANDROUND/>

## Problem

A cyclic array of N elements (N up to 20000) is transformed K times (K up to 10^9): each element becomes the bitwise AND of itself and its two neighbours, simultaneously. Print the final array.

| item | bound |
|---|---|
| cases T | up to 50 |
| N | 3 to 20000 |
| K | 1 to 10^9 |
| values | up to 10^9 |

Sample:

```
2
3 1 
1 2 3 
5 100 
1 11 111 1111 11111 
```

Output:

```
0 0 0 
1 1 1 1 1 
```

## Idea

After K rounds each element is the AND of the original circular window of radius K. When the window covers the whole array the answer is the global AND. Otherwise a sparse table answers each circular window in O(1).

## Why It Works

1. One round ANDs a radius-1 window, and ANDing windows composes, so K rounds give radius K.
2. Beyond radius N/2 the window is the whole circle, a constant.
3. A circular window splits into at most two contiguous ranges (or the global AND).
4. The sparse table answers any contiguous AND as two overlapping power-of-two blocks, using idempotence of AND.

| term | meaning |
|---|---|
| `radius` | min(K, N) |
| `window` | 2 radius + 1 |
| `table[level][i]` | AND over 2^level entries |

## Code

```cpp
        int start = ((index - radius) % count + count) % count;
        const int firstLength = count - start < window ? count - start : window;
        const int firstLevel = logarithm[firstLength];
        result = table[firstLevel][start] &
                 table[firstLevel][start + firstLength - (1 << firstLevel)];
        const int rest = window - firstLength;
        if (rest > 0) {
          const int secondLevel = logarithm[rest];
          result &= table[secondLevel][0] & table[secondLevel][rest - (1 << secondLevel)];
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| build | O(N log N) | O(N log N) |
| one case | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | O(N log N) per case |
| space | O(N log N) |
