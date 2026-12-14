# DCEPC12G - G Force (SPOJ)

<https://www.spoj.com/problems/DCEPC12G/>

## Problem

For a number n:

- Prime(n) is the number of primes less than or equal to n.
- Totient(n) is Euler's totient: how many values in [1, n] are coprime to n.
- F(n) = Prime(n) - Totient(n), clamped to 0 when negative.
- G(n) = Totient(n) ^ (F(n)!), where the factorial sits in the exponent.

Answer G(n) modulo 10^9+7 for T queries.

| item | bound |
|---|---|
| cases T | up to 100 |
| n | 1 to 10000000 |

Sample:

```
1
2
```

Output:

```
1
```

## Idea

Sieve all primes up to the largest query with a byte composite table, keeping the primes in one sorted list. Then per query:

- Prime(n) is `upper_bound` over that prime list.
- Totient(n) is trial division by the listed primes, applying `phi -= phi / p` once per distinct factor, with the leftover `remaining` handled as a final prime factor.
- F(n) = max(0, Prime(n) - Totient(n)); the factorials F! are built once modulo 10^9+6, because the modulus 10^9+7 is prime and Totient(n) is never a multiple of it.
- G(n) = Totient(n) ^ (F!) is a binary exponentiation modulo 10^9+7.

## Why It Works

1. The sieve marks every composite from p\*p, so the surviving values are exactly the primes up to the maximum query, in increasing order.
2. For each distinct prime factor p of n, `phi -= phi / p` turns n into n \* (1 - 1/p) over those primes; a leftover above 1 is prime and is applied the same way.
3. `upper_bound` on the complete prime list counts exactly the primes <= n because the list is sorted and covers the whole range.
4. By Fermat's little theorem, a^(F!) = a^(F! mod (p-1)) for a not divisible by the prime p = 10^9+7; here 1 <= Totient(n) <= n < p, so the reduced exponent is exact.
5. Binary exponentiation then evaluates the power in O(log p) multiplications.

| term | meaning |
|---|---|
| `primeCount` | Prime(n) |
| `totient` | Totient(n) |
| `factor` | F(n) |
| `factorials` | F! modulo 10^9+6 |

## Code

```cpp
  for (int value = 2; value <= maximum; value++) {
    if (composite[value]) continue;
    primes.push_back(value);
```

```cpp
      if (remaining % prime != 0) continue;
      totient -= totient / prime;
      while (remaining % prime == 0) remaining /= prime;
```

```cpp
    if (exponent & 1) result = result * factor % 1000000007;
    factor = factor * factor % 1000000007;
    exponent >>= 1;
```

```cpp
    std::printf("%d\n", power(totients[index], factorials[factor]));
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve to M | O(M log log M) | O(M) |
| each query | O(pi(sqrt M) + log p) | O(1) |

| measure | Big O |
|---|---|
| time | O(M log log M + T \* (pi(sqrt M) + log p)) |
| space | O(M) |

M is the largest query and p = 10^9+7.
