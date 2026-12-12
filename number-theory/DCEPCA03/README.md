# DCEPCA03 - Totient Extreme (SPOJ)

<https://www.spoj.com/problems/DCEPCA03/>

## Problem

For each queried N, H is the double sum of `totient(i) * totient(j)` over `1 <= i, j <= N`. Since the two loops are independent, H equals the square of the totient sum up to N.

| item | bound |
|---|---|
| queries T | 0 < T <= 50 |
| queried N | 0 < N <= 10000 |
| answer H | below 2^63 |

Sample:

```
2
3
10
```

Output:

```
16
1024
```

## Idea

Sieve Euler's totient for every value up to the largest query, build a prefix sum, and answer each query as `prefix[N] * prefix[N]`.

## Why It Works

1. The nested loops add `totient(i) * totient(j)` for every ordered pair, which factors into `(sum totient) * (sum totient)`.
2. A sieve that starts with `totients[x] = x` and, for each prime p, scales every multiple by `(p-1)/p` produces exactly `phi(x)`.
3. `prefixTotients[N]` accumulates the totients from 1 to N, so each query is one lookup.
4. The largest prefix is about 3.04e7, so its square needs 64 bits; `long long` holds it.

| term | meaning |
|---|---|
| `totients` | Euler's totient of each value up to the largest query |
| `prefixTotients` | running sum of totients from 1 to that index |
| `totientSum` | prefix value for one query |
| `largestQuery` | highest N present in the input |

## Code

Sieve and prefix sums, run once for the largest query:

```cpp
  std::vector<int> totients(largestQuery + 1);
  for (int number = 0; number <= largestQuery; number++) totients[number] = number;
  for (int primeCandidate = 2; primeCandidate <= largestQuery; primeCandidate++) {
    if (totients[primeCandidate] != primeCandidate) continue;
    for (int multiple = primeCandidate; multiple <= largestQuery; multiple += primeCandidate) {
      totients[multiple] = totients[multiple] / primeCandidate * (primeCandidate - 1);
    }
  }
  std::vector<long long> prefixTotients(largestQuery + 1, 0);
  for (int number = 1; number <= largestQuery; number++) {
    prefixTotients[number] = prefixTotients[number - 1] + totients[number];
  }
```

One answer per query, squared in 64 bits:

```cpp
  for (int index = 0; index < caseCount; index++) {
    long long totientSum = prefixTotients[queries[index]];
    std::printf("%lld\n", totientSum * totientSum);
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| totient sieve | O(N log log N) | O(N) |
| prefix sums | O(N) | O(N) |
| queries | O(T) | O(T) |

| measure | Big O |
|---|---|
| time | O(N log log N + T) |
| space | O(N) |
