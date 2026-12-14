# UCV2013C - Farmer Cream (SPOJ)

<https://www.spoj.com/problems/UCV2013C/>

## Problem

F fences are lines `y = ax + b` in general position: no two are parallel and no three meet in one point, so every pair crosses. They divide the farm into P plots. The firm pays B per plot, and Farmer Cream has D money left and needs at least M to live. Decide whether the contract leaves him at least M and report the surplus or the shortfall. Several test cases per file, ended by `0 0 0 0`.

| item | bound |
|---|---|
| D | 1 to 10^18 |
| F, B, M | 1 to 10^6 |
| terminator | `0 0 0 0` |

Sample:

```
160 1 70 30
500 3 50 100
250000 40 300 5000
0 0 0 0
```

Output:

```
The firm is trying to bankrupt Farmer Cream by 10 Bsf.
Farmer Cream will have 150 Bsf to spend.
The firm is trying to bankrupt Farmer Cream by 1300 Bsf.
```

## Idea

Adding the k-th line to an arrangement of k-1 lines crosses all k-1 old lines and is cut into k segments, each segment splitting one existing region in two. Starting from one region, that gives `1 + 1 + 2 + ... + F` regions, i.e. `P = F(F+1)/2 + 1` plots. The cost is `B*P`, so the verdict compares `B*P + M` with `D`.

| term | meaning |
|---|---|
| `plots` | number of regions P |
| `total` | B*P, the money the firm charges |
| `d` | D, the money Farmer Cream has |

## Why It Works

1. One line divides the plane into 2 regions, so the formula holds for F = 1.
2. The k-th line crosses each of the k-1 previous lines exactly once (no parallels) in k-1 distinct points (no triple meeting), so it is split into k pieces.
3. Each piece lies inside one region and splits it into two, so the k-th line adds exactly k regions.
4. Summing 1 + 1 + 2 + ... + F yields `F(F+1)/2 + 1`, matching the 7 plots of the 3-line example.
5. The firm asks `B*P` and Farmer Cream must keep M, so he can sign exactly when `B*P + M <= D`; otherwise the shortfall is `B*P + M - D`.
6. When he can sign, the money left to spend is `D - B*P`.

## Code

```cpp
    long long plots = f * (f + 1) / 2 + 1;
    long long total = b * plots;
```

```cpp
    if (total + m > d) {
      std::printf("The firm is trying to bankrupt Farmer Cream by %lld Bsf.\n",
                  total + m - d);
    } else {
      std::printf("Farmer Cream will have %lld Bsf to spend.\n", d - total);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | constant per case |
| space | O(1) |

`f * (f + 1) / 2 + 1` is at most 500000500001 and `b * plots + m` is at most about 5*10^17, well inside the signed 64-bit range.
