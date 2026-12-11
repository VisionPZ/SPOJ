# HS08PAUL - Erdos conjecture (SPOJ)

<https://www.spoj.com/problems/HS08PAUL/>

## Problem

For each n below 10^7, count the primes not larger than n that can be written as x^2 + y^4. Up to 10000 queries.

| item | bound |
|---|---|
| cases T | up to 10000 |
| n | below 10000000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
4
1
2
10
9999999
```

Output:

```
0
1
2
13175
```

## Idea

Sieve the primes up to 10^7, mark every value x^2 + y^4 (about 180 thousand pairs), then build a prefix count of primes that are marked. Each query is a lookup.

## Why It Works

1. The sieve flags exactly the primes.
2. Nested loops over y up to 56 and x up to 3163 cover every representation below the limit.
3. The prefix count at n is exactly the number of marked primes at most n, since each value is counted once.

| term | meaning |
|---|---|
| `composite` | sieve flags |
| `good` | representable primes |
| `prefix` | counts up to each value |

## Code

```cpp
  for (int y = 0;; y++) {
    const long long y4 = static_cast<long long>(y) * y * y * y;
    if (y4 > limit) break;
    for (int x = 0;; x++) {
      const long long value = static_cast<long long>(x) * x + y4;
      if (value > limit) break;
      if (!composite[value]) good[value] = 1;
    }
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | O(limit log log limit) | O(limit) |
| marking | O(sqrt(limit) times limit^(1/4)) | O(limit) |
| queries | O(T) | O(1) |

| measure | Big O |
|---|---|
| time | O(limit log log limit + T) |
| space | O(limit) |
