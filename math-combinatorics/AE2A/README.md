# AE2A - Dice (SPOJ)

<https://www.spoj.com/problems/AE2A/>

## Problem

Throw n fair six-sided dice and ask for the total k. Print the probability in percent, rounded down.

| item | bound |
|---|---|
| test cases t | 1 to 20 |
| dice n | 1 to 1000000 |
| total k | 1 to 1000000 |

Sample:

```
1
1 6
```

Output:

```
16
```

## Idea

Let `ways(n, k)` be the number of throws of n dice with total k and `p = ways(n, k) / 6^n`. The answer is `floor(100 * p)`.

The DP layer `P_i(s) = (sum of P_{i-1}(s-1..s-6)) / 6` computes `p` for n up to 545. For larger n every answer is 0: the maximum probability is non-increasing in n, and the exact integer check `100 * max_s ways(546, s) < 6^546` already puts every percentage below 1.

## Why It Works

1. Each die is uniform on 1..6, so summing the six shifted layers and dividing by 6 is exact probability arithmetic.
2. The maximum layer value cannot grow: `P_{n+1}(m)` is an average of six values of `P_n`, so it is at most `max P_n`.
3. At n = 546 the maximum percentage is below 1 (`100 * max ways < 6^546`, checked with exact integers), so by point 2 every n >= 546 prints 0.
4. For n <= 545 the exact percentage is never within 1/3 of an integer, so IEEE double rounding cannot change the floor.

## Code

```cpp
        for (int s = i; s <= 6 * i; ++s) {
            if (s - 1 <= 6 * (i - 1)) window += cur[s - 1];
            if (s - 7 >= 0) window -= cur[s - 7];
            nxt[s] = window / 6.0;
        }
```

```cpp
        if (n[i] <= LIMIT && k[i] >= n[i] && k[i] <= 6 * n[i] && n[i] > maxN) {
            maxN = n[i];
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| DP up to n = 545 | O(545^2 * 6), about 7.5 * 10^5 window steps | O(545 * 6) doubles |
| one test case | O(1) after the DP | O(1) |
