# NOCHANGE (SPOJ)

<https://www.spoj.com/problems/NOCHANGE/>

## Problem

Pay exactly `x` addollars with coins of values `v1 ... vk`, using counts `c1 >= c2 >= ... >= ck >= 0`: at least as many coins of `v1` as of `v2`, at least as many of `v2` as of `v3`, and so on. Print `YES` when the amount is payable and `NO` otherwise.

| item | bound |
|---|---|
| amount `x` | 1 to 100000 |
| coin kinds `k` | 1 to 5 |
| coin values `vi` | 1 to 10000 |

Sample input:

```
13 3 9 2 1
```

Output:

```
NO
```

## Idea

Let `d1 = c1-c2`, `d2 = c2-c3`, ..., `dk = ck`. Every `d` is non-negative, and substituting `ci = di + ... + dk` gives

`x = d1*v1 + d2*(v1+v2) + ... + dk*(v1+...+vk)`.

So the question is whether `x` is representable with unlimited coins whose values are the prefix sums `v1, v1+v2, ..., v1+...+vk`. A boolean knapsack over `0..x` answers that.

## Why It Works

1. Non-increasing counts `c` and non-negative differences `d` are a bijection, so no valid payment is lost or invented.
2. In the `d` form the coin of index `j` has value `v1+...+vj`, one unbounded coin per prefix.
3. Unbounded knapsack marks exactly the sums reachable from `0` with those coins.
4. Hence `x` is marked exactly when some non-increasing count vector pays it.

## Code

```cpp
        for (int coin : prefix) {
            for (int sum = coin; sum <= amount; ++sum) {
                if (reachable[sum - coin]) {
                    reachable[sum] = true;
                }
            }
        }
```

```cpp
        std::printf("%s\n", reachable[amount] ? "YES" : "NO");
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(k * x) | O(x) |
