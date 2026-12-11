# MAIN8_C - Candies distribution (SPOJ)

<https://www.spoj.com/problems/MAIN8_C/>

## Problem

N candy boxes (up to 50000) with 1 to 10^9 candies each must be shared by K students (up to 10^9) so that every student gets the same number of candies and each student's candies come from a single box. Maximize the per-student amount.

| item | bound |
|---|---|
| cases T | up to 20 |
| boxes N | up to 50000 |
| students K | up to 10^9 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
3 2 
3 1 4
4 1
3 2 3 9
```

Output:

```
3
9
```

## Idea

For a candidate amount x the number of students served is `sum floor(box / x)`, which is non-increasing in x. Bisect the largest x that serves at least K.

## Why It Works

1. Each student takes x candies from one box, so a box of size b serves `floor(b/x)` students.
2. The total served decreases as x grows, so feasibility is monotone.
3. Bisection finds the largest feasible x exactly.
4. If even x = 1 cannot serve K, the answer is 0.

| term | meaning |
|---|---|
| `candies` | box sizes |
| `students` | K |
| `middle` | candidate amount |

## Code

```cpp
    while (low < high) {
      const long long middle = (low + high + 1) / 2;
      long long pieces = 0;
      for (const long long box : candies) pieces += box / middle;
      if (pieces >= students) {
        low = middle;
      } else {
        high = middle - 1;
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N log max) | O(N) |

| measure | Big O |
|---|---|
| time | O(N log 10^9) per case |
| space | O(N) |
