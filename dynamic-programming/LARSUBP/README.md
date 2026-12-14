# LARSUBP - Large subsequence Problem (SPOJ)

<https://www.spoj.com/problems/LARSUBP/>

## Problem

Given a digit string S, count the non-empty subsequences whose digits are strictly increasing, meaning every digit is strictly greater than all previous digits of that subsequence, modulo 10^9+7.

| item | bound |
|---|---|
| cases T | up to 1000 |
| length of S | up to 10000 |
| digits | 0 to 9, no leading zero |

Sample:

```
2
4
7598
```

Output:

```
Case 1: 1
Case 2: 8
```

## Idea

An increasing subsequence can only be extended by a digit greater than its last digit, so the whole state is `dp[d]`, the number of increasing subsequences ending in digit `d`. A character `x` creates `1 + sum(dp[d] for d < x)` new subsequences ending in `x`: the single digit itself plus every older subsequence it can extend. Those are added to `dp[x]`, and the answer is the sum of the ten counters.

| term | meaning |
|---|---|
| `dp[d]` | increasing subsequences ending in digit `d` |
| `ways` | subsequences created by the current character |

## Why It Works

1. Every non-empty increasing subsequence has a unique last digit `d`, so it is counted exactly once in `dp[d]`.
2. A subsequence ending in `d` can be extended by a later character `x` exactly when `d < x`, and `x` alone is always a new subsequence.
3. Reading left to right keeps the order requirement, because extensions only use characters already seen.
4. All counters are reduced modulo 10^9+7, and the final sum is reduced once more.

## Code

```cpp
      long long ways = 1;
      for (int e = 0; e < digit; e++) {
        ways += dp[e];
      }
      ways %= MOD;
      dp[digit] = (dp[digit] + ways) % MOD;
```

```cpp
    long long total = 0;
    for (int d = 0; d < 10; d++) {
      total += dp[d];
    }
    total %= MOD;
```

## Complexity

| phase | time | space |
|---|---|---|
| one string | O(10 * |S|) | O(1) |
| all cases | O(10 * total length) | O(1) |

Each character touches at most ten counters, so the work is linear in the input, and the ten `long long` counters plus the input buffer are the whole state.
