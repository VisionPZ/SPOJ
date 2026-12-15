# TAP2013H - Horace and his primes (SPOJ)

<https://www.spoj.com/problems/TAP2013H/>

## Problem

For an integer n >= 2, write n on the board, then repeatedly replace the number by the sum of its distinct prime divisors, stopping when the number is prime. The order of n is the position of the first prime in that sequence. Given P queries (A, B, K), count how many n in [A, B] have order exactly K.

| item | bound |
|---|---|
| questions P | up to 100000 |
| A, B | 2 <= A <= B <= 1000000 |
| K | 1 to 1000000 |

Sample:

```
1
90 90 3
```

Output:

```
1
```

## Idea

Sieve the sum of distinct prime factors for every n up to 10^6. For a prime n that sum equals n, so its order is 1; for a composite n the sum is strictly smaller than n, so the order of n is one plus the order of the sum, computed in increasing order of n. Then bucket every n by its order and answer each query by two binary searches in the bucket for K.

## Why It Works

1. A prime has only itself as a prime divisor, so the sum equals n and the game ends immediately: order 1.
2. For composite n the sum of distinct prime divisors is strictly below n: with several primes the sum is at most their product, and a single repeated prime p gives p < p^2. So the dynamic programming only visits states that are already known.
3. Each chain decreases until it reaches a prime, so the recurrence `order[n] = 1 + order[factorSum[n]]` terminates with the exact length of the game.
4. Buckets are filled while scanning n upwards, so they are sorted; the number of values in [A, B] is exactly the count above B minus the count below A.
5. The largest possible order for n <= 10^6 is 12, so any K outside 1..12 answers zero.

| term | meaning |
|---|---|
| `factorSum` | sum of the distinct prime divisors of n |
| `order` | number of terms written before the first prime appears |

## Code

```cpp
  for (int number = 2; number <= limit; number++) {
    order[number] = factorSum[number] == number ? 1 : order[factorSum[number]] + 1;
    maxOrder = std::max(maxOrder, order[number]);
  }
```

```cpp
      answer = std::upper_bound(list.begin(), list.end(), high) -
               std::lower_bound(list.begin(), list.end(), low);
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve and orders | O(N log log N) | O(N) |
| all queries | O(P log N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N log log N + P log N), N = 10^6 |
| space | O(N) |
