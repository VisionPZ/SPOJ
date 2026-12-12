# CPRIME - Prime Number Theorem (SPOJ)

<https://www.spoj.com/problems/CPRIME/>

## Problem

For each x (2 ≤ x ≤ 10^8), up to 1000 per file and terminated by 0, the Prime Number Theorem estimates π(x) as x/ln x. Print the percent error |π(x) - x/ln x| / π(x) %, rounded to one decimal digit.

| item | bound |
|---|---|
| cases | up to 1000 |
| x | 2 to 100000000 |
| terminator | 0 |

Sample:

```
10000000
2
3
5
1234567
0
```

Output:

```
6.6
188.5
36.5
3.6
7.7
```

## Idea

The exact π(x) is needed, so sieve every odd number up to the largest x once, bit-packed: index i stands for the odd number 2i+1. Queries are answered in sorted order by a single pass over the sieve, keeping a running count of odd primes; π(x) is that count plus one for the prime 2. Each answer is then |π(x) - x/ln x| / π(x) · 100 printed with one decimal.

## Why It Works

1. A sieve marks exactly the composite odd numbers, so an unmarked index i at or below (x-1)/2 is an odd prime ≤ x.
2. Every prime above 2 is odd, hence π(x) = 1 + (number of unmarked odd indices ≤ (x-1)/2) for x ≥ 2.
3. Processing the queries in ascending order never rescans an index: the running count is monotone, so the total scan is O(max x) for any number of queries.
4. The error formula only needs π(x) exactly and a double-precision logarithm; x ≤ 10^8 keeps x/ln x far inside the exact integer range of the double mantissa.

| term | meaning |
|---|---|
| `limit` | largest queried x |
| `oddCount` | how many odd numbers the sieve covers |
| `oddPrimes` | running count of prime odd numbers |
| `primesAt` | exact π(x) per query |

## Code

The bit-packed odd sieve:

```cpp
  for (int prime = 3; prime * prime <= limit; prime += 2) {
    if (isComposite(prime / 2)) {
      continue;
    }
    for (long long multiple = 1LL * prime * prime; multiple <= limit;
         multiple += 2LL * prime) {
      mark(static_cast<int>(multiple / 2));
    }
  }
```

The single sorted pass that counts primes:

```cpp
  for (int position : order) {
    while (2 * scanned + 1 <= queries[position]) {
      if (scanned >= 1 && !isComposite(scanned)) {
        oddPrimes++;
      }
      scanned++;
    }
    primesAt[position] = oddPrimes + 1;
  }
```

The percent error:

```cpp
  for (int index = 0; index < static_cast<int>(queries.size()); index++) {
    const double estimate =
        queries[index] / std::log(static_cast<double>(queries[index]));
    const double error =
        std::fabs(primesAt[index] - estimate) / primesAt[index] * 100.0;
    std::printf("%.1f\n", error);
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | O(limit log log limit) | O(limit/16) bytes |
| counting | O(limit) | O(queries) |
| queries | O(q log q) for the sort | O(q) |

| measure | Big O |
|---|---|
| time | O(limit log log limit + q log q) |
| space | O(limit/16 + q) |
