# FUNPROB - Yanu in Movie theatre (SPOJ)

<https://www.spoj.com/problems/FUNPROB/>

## Problem

N people pay with Rs 10 notes and M people pay with Rs 5 notes for a Rs 5 ticket. The counter starts with no change. What is the probability that every Rs 10 customer can be given Rs 5 change, over a uniformly random queue order?

| item | bound |
|---|---|
| N (Rs 10 holders) | fits in a 32-bit integer |
| M (Rs 5 holders) | fits in a 32-bit integer |
| input | lines of `N M`, terminated by `0 0` |

Sample:

```
1 0
0 1
41 41
0 0
```

Output:

```
0.000000
1.000000
0.023810
```

## Idea

A Rs 5 customer increases the change reserve by one, a Rs 10 customer decreases it by one. The queue works exactly when every prefix has at least as many Rs 5 customers as Rs 10 customers, so the count of good orders is the ballot number. With M >= N the probability is `(M - N + 1) / (M + 1)`; with N > M it is zero because the reserve must go negative.

## Why It Works

1. Of all `C(N+M, N)` orders, the ballot theorem counts `C(N+M, N) * (M - N + 1) / (M + 1)` orders whose every prefix keeps fives >= tens.
2. Dividing by the total cancels the binomial and leaves `(M - N + 1) / (M + 1)`, independent of N in the denominator.
3. When N > M every order fails at the first point where tens exceed fives, and the formula would be negative, so it is clamped to 0.
4. `M - N + 1` can reach `2^31` at the extreme, so the arithmetic is done in 64-bit integers before converting to double.

| term | meaning |
|---|---|
| `tenCount` | N, customers needing change |
| `fiveCount` | M, customers supplying change |

## Code

```cpp
  while (std::scanf("%lld %lld", &tenCount, &fiveCount) == 2) {
    if (tenCount == 0 && fiveCount == 0) break;
```

```cpp
    if (tenCount > fiveCount) {
      std::printf("%.6f\n", 0.0);
    } else {
      double change = static_cast<double>(fiveCount - tenCount + 1);
      double total = static_cast<double>(fiveCount + 1);
      std::printf("%.6f\n", change / total);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one line | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of input lines |
| space | O(1) |
