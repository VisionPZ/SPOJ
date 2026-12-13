# MAXSUMSQ - Maximum Sum Sequences (SPOJ)

<https://www.spoj.com/problems/MAXSUMSQ/>

## Problem

For each test case, over all contiguous non-empty segments of an array of n integers, report the maximum segment sum X and how many segments reach it. T ≤ 35, n ≤ 100000, -1000 ≤ Ai ≤ 1000.

Sample:

```
2
3
-1 -1 -1
4
2 0 -2 2
```

Output:

```
-1 3
2 4
```

## Idea

Kadane carried with a count: `bestEnding` is the maximum sum of a segment ending at the current index and `waysEnding` counts the segments ending there with that sum. Each new element extends every best segment, starts a fresh one, or does both when the sums tie; the ending pair is then folded into the global pair.

## Why It Works

1. Every segment ends at exactly one index, so adding `waysEnding` at the indices where `bestEnding == bestOverall` counts each maximum segment once.
2. A segment ending at i is a best segment ending at i-1 extended by a_i, or the single element a_i. Extending wins when `bestEnding + a_i > a_i`, loses when it is smaller, and ties when `bestEnding == 0`.
3. On a tie both families reach the same sum, so the counts add: `waysEnding += 1`.
4. When `bestEnding + a_i < a_i` the previous prefix is negative and can never help a later segment, so resetting keeps `bestEnding` the true maximum ending at i.
5. The count is at most n(n+1)/2 = 5000050000 for n = 100000, which does not fit 32 bits, so both values are 64-bit.

| term | meaning |
|---|---|
| `bestEnding` | maximum sum of a segment ending at the current index |
| `waysEnding` | number of segments ending there with that sum |
| `bestOverall` | maximum sum over all segments so far |
| `waysOverall` | number of segments reaching it |

## Code

```cpp
      if (index == 0 || bestEnding + value < value) {
        bestEnding = value;
        waysEnding = 1;
      } else if (bestEnding + value == value) {
        bestEnding += value;
        waysEnding += 1;
      } else {
        bestEnding += value;
      }
```

```cpp
      if (index == 0 || bestEnding > bestOverall) {
        bestOverall = bestEnding;
        waysOverall = waysEnding;
      } else if (bestEnding == bestOverall) {
        waysOverall += waysEnding;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the total input |
| space | O(1) |
