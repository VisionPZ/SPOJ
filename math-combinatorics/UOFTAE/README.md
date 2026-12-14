# UOFTAE - Foxlings (SPOJ)

<https://www.spoj.com/problems/UOFTAE/>

## Problem

N Foxlings share M crackers. Foxling i must receive at least A_i and at most B_i crackers, every cracker is given away whole, and the number of valid distributions is asked modulo 10^9+7. There are T scenarios.

| item | bound |
|---|---|
| cases T | up to 100 |
| Foxlings N | 1 to 200 |
| crackers M | 1 to 200 |
| A_i, B_i | 1 to 200, A_i <= B_i |

Sample:

```
2
2 5
1 4
2 6
3 5
2 2
2 9
2 3
```

Output:

```
3
0
```

## Idea

A distribution is a vector x_i with A_i <= x_i <= B_i and sum x_i = M, so the answer is the coefficient of x^M in the product of the polynomials x^A_i + x^A_i+1 + ... + x^B_i. Process the Foxlings one by one keeping `ways[j]`, the number of distributions of j crackers among those already processed. Multiplying by one Foxling's factor replaces `ways[j]` with the sum over the window [j-B_i, j-A_i], and a prefix sum answers each window in constant time.

## Why It Works

1. Expanding the product, the coefficient of x^M counts exactly the tuples with each x_i in its range and total M.
2. After k Foxlings, `ways[j]` equals that coefficient for the first k factors, by induction.
3. The new coefficient at j is the old sum over j-B_i <= t <= j-A_i; the prefix array holds all old partial sums, so the window is one subtraction.
4. Ranges are clamped to [0, M] because a negative or oversized partial sum can never contribute to the final coefficient, and all arithmetic is done modulo 10^9+7.

## Code

```cpp
            prefix[0] = 0;
            for (int sum = 0; sum <= m; ++sum) {
                prefix[sum + 1] = (prefix[sum] + ways[sum]) % MOD;
            }
```

```cpp
                int from = sum - high;
                int to = sum - low;
                long long result = 0;
                if (to >= 0) {
                    if (from < 0) {
                        from = 0;
                    }
                    result = (prefix[to + 1] - prefix[from] + MOD) % MOD;
                }
                ways[sum] = result;
```

## Complexity

| phase | time | space |
|---|---|---|
| one scenario | O(N * M) | O(M) |
| all scenarios | O(T * N * M) | O(M) |
