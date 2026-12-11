# PHT - Pigeonhole Tower (SPOJ)

<https://www.spoj.com/problems/PHT/>

## Problem

A tower of L levels holds L rooms on level 1, L-1 on level 2, ..., 1 room on level L. Every room uses 3 wood walls, and rooms in the same row share their side walls. Given n wood walls, what is the maximum number of levels?

| item | bound |
|---|---|
| cases T | up to 100000 |
| n | 1 to 10^12 |

Sample:

```
2
15
24
```

Output:

```
Case 1: 3
Case 2: 4
```

## Idea

Level k is a row of k rooms: k bottom walls plus k+1 side walls, because neighbours share a side. One level costs 2k+1 walls, so L levels cost `sum(2k+1) = L(L+2) = (L+1)^2 - 1`. The largest L for n walls is therefore `floor(sqrt(n+1)) - 1`, computed with an integer square root.

## Why It Works

1. A row of k rooms has k bottoms and k+1 verticals, so 2k+1 walls.
2. Summing 2k+1 over k = 1..L gives L(L+1) + L = (L+1)^2 - 1.
3. L levels fit exactly when (L+1)^2 <= n+1, so the maximum is floor(sqrt(n+1)) - 1.
4. The square root is corrected up and down by exact integer comparisons, so floating-point rounding can never shift the answer.

## Code

```cpp
    long long target = walls + 1;
    long long root = static_cast<long long>(std::sqrt(static_cast<long double>(target)));
    while (root * root > target) root--;
    while ((root + 1) * (root + 1) <= target) root++;
```

```cpp
    std::printf("Case %d: %lld\n", index, root - 1);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |
| whole input | O(T) | O(1) |
