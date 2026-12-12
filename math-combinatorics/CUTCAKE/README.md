# CUTCAKE - Cake (SPOJ)

<https://www.spoj.com/problems/CUTCAKE/>

## Problem

A round cake is cut by straight vertical cuts. With c cuts the maximum number of pieces is c(c+1)/2 + 1. Given n guests (1 <= n <= 10^11, t <= 1000 cases) find the minimum number of cuts that yields at least n pieces.

| item | bound |
|---|---|
| cases t | 1000 |
| guests n | 1 to 10^11 |

Sample:

```
2
1
2
```

Output:

```
0
1
```

## Idea

The answer is the smallest c with c(c+1)/2 + 1 >= n. The maximum is strictly increasing in c, so a binary search over c in [0, 2000000] finds it exactly with 64-bit integer arithmetic and no floating point.

## Why It Works

1. The c-th cut crosses at most c-1 earlier cuts, so it is split into at most c segments and adds at most c pieces.
2. Starting from one piece, the maximum after c cuts is 1 + 1 + 2 + ... + c = c(c+1)/2 + 1.
3. Every count between c+1 and that maximum is reachable with c cuts, so "at least n pieces" is exactly the predicate c(c+1)/2 + 1 >= n.
4. The maximum grows strictly with c, so the binary search returns the smallest feasible c; n = 1 gives c = 0.

## Code

```cpp
        long long low = 0;
        long long high = 2000000;
        while (low < high) {
            long long mid = low + (high - low) / 2;
            if (mid * (mid + 1) / 2 + 1 >= n) {
                high = mid;
            } else {
                low = mid + 1;
            }
        }
```

```cpp
        if (std::scanf("%lld", &n) != 1) {
            return 0;
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log n) | O(1) |
| all t cases | O(t log n) | O(1) |
