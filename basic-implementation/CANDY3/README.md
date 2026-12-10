# CANDY3 — Candy III (SPOJ)

<https://www.spoj.com/problems/CANDY3/>

## Problem

For each test case, N children bring some candies. Decide whether the total can be split into N exactly equal heaps, printing YES or NO.

Input is T cases, each preceded by a blank line: N then N candy counts.

| item | bound |
|---|---|
| input file | at most 1 MB |
| candy counts | large integers |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2

5
5
2
7
3
8

6
7
11
2
7
3
4
```

Output:

```
YES
NO
```

## Idea

Sum the counts and check whether the sum is a multiple of N. The sum is accumulated in a 128-bit integer and each count is read as an unsigned 64-bit integer, so even extreme values cannot overflow.

## Why It Works

1. The candies can be split into N equal heaps exactly when N divides the total.
2. The total is a sum of non-negative counts, so exact 128-bit accumulation keeps the divisibility test exact.
3. N equal heaps need N at least 1; a zero count of children is reported as NO.

| term | meaning |
|---|---|
| `total` | 128-bit sum of all candy counts |
| `dividable` | `total % children == 0` |

## Code

**One test case.** Read, accumulate, test.

```cpp
    __int128 total = 0;
    for (int index = 0; index < children; index++) {
      unsigned long long candies;
      if (std::scanf("%llu", &candies) != 1) return 0;
      total += candies;
    }
    const bool dividable = children > 0 && total % children == 0;
    std::printf("%s\n", dividable ? "YES" : "NO");
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(1) |
| all cases | O(total numbers) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input size |
| space | O(1) |
