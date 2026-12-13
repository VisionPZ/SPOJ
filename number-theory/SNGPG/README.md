# SNGPG - Prime number questions (SPOJ)

<https://www.spoj.com/problems/SNGPG/>

## Problem

Count primes p in [a, b] such that p²+1 or p²+2 is prime, with 0 and 1 counted as primes.

| item | bound |
|---|---|
| cases t | t < 100 |
| a | 0 ≤ a < 50001 |
| b | a < b < 100001 |

Sample:

```
2
0 1
4 5
```

Output:

```
2
0
```

## Idea

Only p = 0, 1, 2, 3 can qualify. For an odd prime p the value p²+1 is even and greater than 2, so it is composite. For a prime p that is not a multiple of 3, p² ≡ 1 (mod 3), so p²+2 is divisible by 3 and greater than 3, so it is composite too. Every prime above 3 is odd and not a multiple of 3, so none of them qualify. The four small values do qualify, so the answer is the count of {0, 1, 2, 3} inside [a, b].

## Why It Works

1. A prime p ≥ 5 is odd, so p² is odd, p²+1 is even, and p²+1 ≥ 26 > 2: p²+1 is not prime.
2. A prime p ≥ 5 is not a multiple of 3, so p² ≡ 1 (mod 3), and 3 divides p²+2 ≥ 27: p²+2 is not prime.
3. p = 0: 0²+2 = 2 is prime; p = 1: 1²+1 = 2 and 1²+2 = 3 are prime; p = 2: 2²+1 = 5 is prime; p = 3: 3²+2 = 11 is prime.
4. Exactly the four values 0, 1, 2, 3 qualify, so a query is answered by counting them in [a, b].

| term | meaning |
|---|---|
| `low`, `high` | the query range a, b |

## Code

```cpp
    if (std::scanf("%d %d", &low, &high) != 2) return 0;
```

```cpp
    for (int value = 0; value <= 3; value++) {
      if (value >= low && value <= high) answer++;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | constant per query |
| space | O(1) |
