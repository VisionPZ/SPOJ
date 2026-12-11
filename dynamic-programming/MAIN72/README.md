# MAIN72 - Subset Sums (SPOJ)

<https://www.spoj.com/problems/MAIN72/>

## Problem

For T test cases, each an array of N integers between 0 and 1000, print the sum of every integer that can be written as the sum of at least one subset of the array (each distinct value counted once).

| item | bound |
|---|---|
| test cases T | given on the first line |
| N | 1 to 100 |
| values | 0 to 1000 |
| judge limit | 1 s, 1536 MB |

Sample:

```
2
2
0 1
3
2 3 2
```

Output:

```
1
21
```

## Idea

Keep the set of reachable subset sums as a bitset: bit s is set when some subset sums to s. Start with only 0 reachable; for each value v, the new set is the old set united with the old set shifted by v. At the end, add up the indices of all set bits.

## Why It Works

1. Every subset of the first j values either avoids the j-th value, keeping an old sum, or includes it, adding v to an old sum.
2. `reachable |= reachable << v` performs exactly that union in one machine operation per word.
3. The largest possible sum is 100 * 1000, so a 100001-bit set holds every reachable sum.
4. The total can exceed 2^31 (about 5 * 10^9 at most), so it is accumulated in a 64-bit integer.

| term | meaning |
|---|---|
| `reachable` | bitset of achievable subset sums |
| `max_sum` | 100 * 1000, the largest possible sum |

## Code

```cpp
        std::bitset<max_sum + 1> reachable;
        reachable[0] = 1;
        for (int j = 0; j < n; ++j) {
            int value = 0;
            if (std::scanf("%d", &value) != 1) {
                return 0;
            }
            reachable |= reachable << value;
        }
```

```cpp
        long long total = 0;
        for (int sum = 1; sum <= max_sum; ++sum) {
            if (reachable[sum]) {
                total += sum;
            }
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(N * max_sum / 64 + max_sum) | O(max_sum / 64) |
