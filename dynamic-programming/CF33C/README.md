# CF33C - Wonderful Randomized Sum (SPOJ)

<https://www.spoj.com/problems/CF33C/>

## Problem

Choose a prefix and a suffix of the sequence, negate the prefix, then negate the suffix (they may intersect), and maximize the total sum.

| item | bound |
|---|---|
| cases T | not stated |
| n | 1 to 100000 |
| values | -10000 to 10000 |
| time limit | 1 s |
| source limit | 50000 B |

Sample:

```
3
3
-1 -2 -3
5
-4 2 0 5 0
5
-1 10 -5 10 -2
```

Output:

```
6
11
18
```

## Idea

Negating a prefix and a suffix leaves a sign pattern of `-` on a prefix, `+` on the middle, `-` on a suffix, so the final sum is `total - 2 * (prefixSum + suffixSum)`. Minimizing that bracket over all splits is the same as `total - maxSubarray`, hence the answer is `2 * maxSubarray - total`, where the empty subarray is allowed (Kadane's scan).

## Why It Works

1. An element is negated once outside the intersection of the two ranges and twice inside it, so the final signs are exactly prefix `-`, middle `+`, suffix `-`.
2. The final sum is `total - 2 * (prefixSum + suffixSum)` for the negated parts.
3. The bracket equals `total - middleSum`, and the largest middle sum over all contiguous middles is `maxSubarray` (0 for the empty middle).
4. Therefore the best sum is `total - 2 * (total - maxSubarray) = 2 * maxSubarray - total`, and Kadane's scan finds the maximum subarray in one pass.

| term | meaning |
|---|---|
| `total` | sum of the whole sequence |
| `best` | maximum subarray sum, at least 0 |
| `current` | best subarray sum ending at the current index |

## Code

```cpp
      current += value;
      if (current > best) best = current;
      if (current < 0) current = 0;
```

```cpp
    std::printf("%lld\n", 2 * best - total);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1) |
