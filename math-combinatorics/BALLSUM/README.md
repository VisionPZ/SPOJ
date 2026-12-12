# BALLSUM - Ball sum (SPOJ)

<https://www.spoj.com/problems/BALLSUM/>

## Problem

A bag holds balls numbered 1 to N. Two distinct balls are drawn and their sum compared with K (K <= N). Print the probability that the sum is at most K as a reduced fraction p/q, or `0`/`1` for those values. Each test case is a pair N K, and `-1 -1` ends the input.

| item | bound |
|---|---|
| N | 0 to 10^9 |
| K | 0 to N |

Sample:

```
3 2
100 5
10 6
-1 -1
```

Output:

```
0
2/2475
2/15
```

## Idea

Count favorable unordered pairs with a closed form. For a fixed smaller ball a, the larger ball b runs from a+1 to K-a, giving `max(0, K - 2a)` options. Summing over a up to `t = floor((K-1)/2)` gives `t * (K - t - 1)` favorable pairs out of `N(N-1)/2`.

## Why It Works

1. Every unordered draw is one pair `a < b`, so the sample space has `N(N-1)/2` outcomes.
2. Since `K <= N`, the bound `b <= N` never binds: `K - a <= N - 1` for `a >= 1`.
3. For a fixed a the valid b form the interval `[a+1, K-a]`, whose size is `K - 2a` when positive.
4. The arithmetic series `sum (K - 2a)` for a from 1 to t equals `t(K - t - 1)`.
5. Dividing both counts by their gcd yields the reduced fraction.

| term | meaning |
|---|---|
| `half` | t, the largest a with a positive count |
| `favorable` | number of pairs with sum at most K |
| `total` | C(N, 2) |

## Code

The closed form:

```cpp
    long long half = limit >= 2 ? (limit - 1) / 2 : 0;
    long long favorable = half * (limit - half - 1);
    long long total = ballCount * (ballCount - 1) / 2;
```

Reduction and output:

```cpp
    long long divisor = gcd(favorable, total);
    favorable /= divisor;
    total /= divisor;
    if (favorable == total) {
      std::printf("1\n");
    } else {
      std::printf("%lld/%lld\n", favorable, total);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(log N) | O(1) |

| measure | Big O |
|---|---|
| time | O(log N) per case |
| space | O(1) |
