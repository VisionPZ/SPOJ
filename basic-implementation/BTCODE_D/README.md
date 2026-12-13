# BTCODE_D - Chakra's restaurants (SPOJ)

<https://www.spoj.com/problems/BTCODE_D/>

## Problem

M restaurants each open in exactly one of N time slots. In slot j restaurant i has Aij waiters, Bij customers and price Cij per served customer; one waiter serves at most one customer. Maximize the total profit of one day.

| item | bound |
|---|---|
| test cases t | up to 50 |
| restaurants M | 1 to 100 |
| slots N | 1 to 100 |
| waiters, customers | 1 to 5000 |
| price | 0 to 10^9 |

Sample:

```
1
2 3
1 2 3
3 2 1
3 2 1
1 2 3
4 5 2
3 1 6
```

Output:

```
16
```

## Idea

Restaurants do not compete for slots, so each one independently picks its best slot. For restaurant i the answer is `max over j of min(Aij, Bij) * Cij`, and the day's profit is the sum of these M maxima.

## Why It Works

1. In slot j restaurant i can serve at most `min(Aij, Bij)` customers, since each waiter handles one customer and each customer needs one waiter.
2. Each served customer pays `Cij`, and `Cij >= 0`, so serving fewer is never better: the slot is worth exactly `min(Aij, Bij) * Cij`.
3. More than one restaurant may be open in the same slot, so one restaurant's choice never restricts another's.
4. The optimum is therefore the sum of the per-restaurant maxima. The largest possible value is `100 * 5000 * 10^9 = 5 * 10^14`, which fits in a signed 64-bit integer, so `long long` is exact.

## Code

```cpp
        int served = waiters[i][j] < customers[i][j] ? waiters[i][j] : customers[i][j];
        long long earned = 1LL * served * price;
        if (earned > best) best = earned;
```

```cpp
    std::printf("%lld\n", profit);
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(MN) | O(MN) |
| all test cases | O(tMN) | O(MN) |

The two stored tables are at most 100 x 100 integers each, and every input cell is read once.
