# GAMES — Games (SPOJ)

<https://www.spoj.com/problems/GAMES/>

## Problem

A player's average score over some games is given as a decimal with at most four places. Scores are non-negative integers. Find the minimum number of games that could produce this average.

| item | bound |
|---|---|
| cases t | up to 1000 |
| average | 1 to 1000000, at most 4 decimals |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3
5
5.5
30.25
```

Output:

```
1
2
4
```

## Idea

Write the average as an exact fraction with denominator 10^4 and reduce it. The total score is an integer, so the number of games must be a multiple of the reduced denominator, and the smallest such multiple is the denominator itself.

## Why It Works

1. The average is `numerator / denominator` with integers, so the total score is `games * numerator / denominator`.
2. That total is an integer exactly when `games` is a multiple of `denominator / gcd(numerator, denominator)`.
3. The minimum positive multiple is the reduced denominator.
4. Parsing the decimal with four fixed places keeps the fraction exact.

| term | meaning |
|---|---|
| `numerator` | average times 10^4 |
| `denominator` | 10^4 |
| `greatestCommonDivisor` | Euclid |

## Code

```cpp
    const long long numerator = whole * 10000 + fraction;
    const long long denominator = 10000;
    std::printf("%lld\n", denominator / greatestCommonDivisor(numerator, denominator));
```

## Complexity

| phase | time | space |
|---|---|---|
| one value | O(log 10^4) | O(1) |

| measure | Big O |
|---|---|
| time | O(t) with a tiny constant |
| space | O(1) |
