# GSHOP - Rama and Friends (SPOJ)

<https://www.spoj.com/problems/GSHOP/>

## Problem

Given n integers in non-decreasing order, perform exactly k operations, each negating one array element (an element may be negated zero or more times), and maximize the final sum.

Input starts with the case count T. Each case gives n and k on one line, then n non-decreasing integers on the next line. Output one maximum sum per case.

| item | bound |
|---|---|
| cases T | 1 to 10 |
| elements n | 1 to 100 |
| flips k | 1 to 100 |
| array values | -100000 to 100000 |
| judge limit | 106 ms, 1536 MB |

Sample input:

```
1
3 1
-1 -1 1
```

Sample output:

```
1
```

## Idea

Negating a negative `x` gains `2|x|`, negating a positive `x` costs `2|x|`, and negating the same element twice changes nothing. So flip the most negative elements first. If flips remain, an even count is free (pair them on one element); an odd count must change one sign, so it pays `2 * min|x|` unless a zero is present to absorb it.

## Why It Works

1. The final value of an element depends only on the parity of the flips assigned to it, so any multiset of parities with an odd number of odd entries for odd k is realizable.
2. While negatives remain and flips remain, flipping a negative `x` gains `2|x|`; the largest gain comes from the smallest value, so sorted order is optimal.
3. If `k` exceeds the negative count, leaving one negative unflipped loses `2|x| >= 2 * min|x|`, so flipping all negatives is never worse than holding a flip back.
4. After that, leftover flips pair up for free; a single odd leftover is best spent on the smallest absolute value, and a zero makes it cost nothing.
5. The generator checks this greedy against an exact flip-partition DP on every small array, and on 300 random arrays.

| term | meaning |
|---|---|
| `gain` | total `-x` over flipped negatives |
| `penalty` | `2 * smallest` for an odd leftover without a zero |
| `leftover` | flips after all profitable negations |

## Code

```cpp
      if (value < 0) {
        if (negatives < operationCount) gain -= value;
        negatives++;
      } else if (value == 0) {
        zeros++;
      }
```

```cpp
    int flipped = std::min(negatives, operationCount);
    int leftover = operationCount - flipped;
    long long penalty = 0;
    if (zeros == 0 && leftover % 2 == 1) penalty = 2 * smallest;
    std::printf("%lld\n", total + 2 * gain - penalty);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n log n) | O(n) |

| measure | Big O |
|---|---|
| time | n log n per case, from the sort |
| space | n ints for the array |
