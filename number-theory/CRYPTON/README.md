# CRYPTON - Crypto Keys (SPOJ)

<https://www.spoj.com/problems/CRYPTON/>

## Problem

Each test case gives a key K, the product of two primes, and a minimum factor size L.
If the smallest prime factor of K is strictly less than L, print `BAD p` with that
factor; otherwise print `GOOD`. The input ends with `0 0`.

| item | bound |
|---|---|
| test cases | at most 20 |
| K | 4 to 10^100 |
| L | 2 to 10^6 |

Sample:

```
143 10
143 20
667 20
667 30
2573 30
2573 40
0 0
```

Output:

```
GOOD
BAD 11
GOOD
BAD 23
GOOD
BAD 31
```

## Idea

K does not fit in any machine integer, so it is kept as a decimal string and split
into base-10^9 limbs. A sieve supplies every prime below 10^6 once. For each case,
primes are tested in increasing order while they are below L, and K mod p is
computed by walking the limbs. The first prime that divides K is the answer; if no
prime below L divides K, the answer is `GOOD`.

## Why It Works

1. K is the product of two primes, so its smallest prime factor is its smaller factor.
2. Testing primes in increasing order and stopping at the first divisor therefore
   returns exactly the smallest factor.
3. Only primes strictly below L matter: a factor equal to L is not "strictly less".
4. If no prime below L divides K, both factors are at least L, so the key is `GOOD`.
5. Base-10^9 limbs make K mod p exact: each step keeps a remainder below p, and
   `rest * 10^9 + limb` stays under 10^15, which fits in 64 bits.

## Code

```cpp
int remainder(const BigKey& key, int divisor) {
  long long rest = 0;
  for (int index = key.count - 1; index >= 0; --index) {
    rest = (rest * kBase + key.limbs[index]) % divisor;
  }
  return static_cast<int>(rest);
}
```

```cpp
    for (std::size_t index = 0; index < primes.size(); ++index) {
      int prime = primes[index];
      if (prime >= limit) break;
      if (remainder(key, prime) == 0) {
        smallest = prime;
        break;
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | O(10^6 log log 10^6) | O(10^6) |
| one case | O(pi(L) * digits / 9) | O(1) |

| measure | Big O |
|---|---|
| time | at most 20 cases times 78498 primes times 12 limbs |
| space | O(10^6) for the sieve plus 12 limbs per key |
