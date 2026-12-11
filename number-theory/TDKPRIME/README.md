# TDKPRIME - Finding the Kth Prime (SPOJ)

<https://www.spoj.com/problems/TDKPRIME/>

## Problem

Answer Q queries, each asking for the K-th prime number.

| item | bound |
|---|---|
| queries Q | up to 50000 |
| K | 1 to 5000000 |

Sample:

```
7
1
10
100
1000
10000
100000
1000000
```

Output:

```
2
29
541
7919
104729
1299709
15485863
```

## Idea

Read every query, take the largest K, sieve all odd numbers up to an upper
bound for the K-th prime, and store the primes in order. Each query is then a
direct lookup at index K-1.

## Why It Works

1. For K >= 6 the K-th prime is below `K * (ln K + ln ln K)`, a classical
   bound, so the sieve covers every requested prime.
2. The sieve keeps only odd numbers: index i represents `2i+1`, and crossing
   out starts at `(2i+1)^2` with step `2(2i+1)`, which visits exactly the odd
   multiples.
3. Collecting the unmarked odds in increasing order plus the prime 2 yields
   the primes in their true order, so the K-th one is at index K-1.
4. Queries smaller than the largest share the same table.

| term | meaning |
|---|---|
| `limit` | upper bound for the largest requested prime |
| `composite[i]` | 1 when `2i+1` is composite |

## Code

```cpp
        double n = static_cast<double>(largest);
        limit = static_cast<int>(n * (std::log(n) + std::log(std::log(n)))) + 10;
```

```cpp
    std::vector<char> composite(static_cast<size_t>(limit / 2 + 1), 0);
    composite[0] = 1;
    for (long long value = 3; value * value <= limit; value += 2) {
        if (composite[static_cast<size_t>(value / 2)] == 0) {
            for (long long multiple = value * value; multiple <= limit;
                 multiple += 2 * value) {
                composite[static_cast<size_t>(multiple / 2)] = 1;
            }
        }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | O(L log log L) | O(L / 2) |
| queries | O(Q) | O(K) primes |

| measure | Big O |
|---|---|
| time | L = bound for the largest K |
| space | half a byte-array plus the prime list |
