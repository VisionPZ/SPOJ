# TIP1 — Totient in permutation (easy) (SPOJ)

<https://www.spoj.com/problems/TIP1/>

## Problem

For each query `M`, print the `N` with `1 < N < M` for which `PHI(N)` is a digit permutation of `N` and `N/PHI(N)` is minimal; on equal ratios print the greatest `N`, and `No solution.` when no such `N` exists.

| item | bound |
|---|---|
| test cases T | 1 < T < 10^5 |
| query M | 1 < M < 10^7 |
| judge limit | 1.399 s, 1536 MB, 10000 B source |

Sample:

```
3
22
222
2222
```

Output:

```
21
63
291
```

## Idea

Sieve Euler's totient up to the largest queried `M`, then test every `n` for a digit permutation of `phi(n)` and keep the best `n/phi(n)` seen so far. Queries are answered offline in increasing `M` while one sweep over `n` runs, so the prefix best is already known when each query is reached.

Only numbers whose digit sum modulo 9 matches their totient's can be permutations, and the full digit-count test runs on that remainder.

## Why It Works

1. The linear sieve computes `phi(n)` exactly: a prime `p` contributes `p-1`, and for `p | n` the totient is multiplied by `p`.
2. `isPermutation` cancels digit counts of `n` against `phi(n)`; a leftover count means different digits or a different number of digits, so `phi(n)` is not a permutation.
3. Scanning `n` upward and replacing the best on `n * bestPhi <= bestN * phi(n)` keeps the minimal ratio and, on equality, the greatest `n`, which is exactly the tie rule.
4. Sorting queries by `M` and answering each with the best `n < M` gives the same result as a per-query scan with one pass in total.

## Code

**Totient sieve.** Each composite is generated once from its smallest prime factor.

```cpp
    for (unsigned prime : primes) {
      const Wide next = static_cast<Wide>(value) * prime;
      if (next >= limit) break;
      composite[static_cast<size_t>(next)] = 1;
      if (value % prime == 0) {
        phi[static_cast<size_t>(next)] = phi[value] * prime;
        break;
      }
      phi[static_cast<size_t>(next)] = phi[value] * (prime - 1);
    }
```

**Offline sweep.** Queries are answered before `n` reaches their `M`, then `n` is tested as a candidate with an exact cross-multiplied ratio comparison.

```cpp
  for (unsigned value = 2; value < maxQuery; value++) {
    while (next < order.size() && queries[order[next]] <= value) {
      answer[order[next]] = bestValue;
      next++;
    }
    if (value % 9 != phi[value] % 9) continue;
    if (!isPermutation(value, phi[value])) continue;
    if (bestValue == 0 ||
        static_cast<Wide>(value) * bestPhi <= static_cast<Wide>(bestValue) * phi[value]) {
      bestValue = value;
      bestPhi = phi[value];
    }
  }
```

**Permutation test.** Digit counts of `n` are increased and those of `phi(n)` decreased.

```cpp
static bool isPermutation(unsigned first, unsigned second) {
  int counts[10] = {0};
  while (first) {
    counts[first % 10]++;
    first /= 10;
  }
  while (second) {
    counts[second % 10]--;
    second /= 10;
  }
  for (int digit = 0; digit < 10; digit++) {
    if (counts[digit] != 0) return false;
  }
  return true;
}
```

## Complexity

| phase | time | space |
|---|---|---|
| totient sieve | O(M) | O(M) |
| candidate sweep | O(M) | O(M) |
| sorting queries | O(T log T) | O(T) |
| answering queries | O(T log T) | O(T) |

| measure | Big O |
|---|---|
| time | O(M + T log T) |
| space | O(M) |

At `M = 10^7` the sieve stores one 32-bit totient per number, about 40 MB of the 1536 MB limit.
