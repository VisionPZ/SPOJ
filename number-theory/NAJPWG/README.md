# NAJPWG - Playing with GCD (SPOJ)

<https://www.spoj.com/problems/NAJPWG/>

## Problem

Count the unordered pairs `(x, y)` with `1 <= x, y <= N` whose gcd is greater than 1, and print the count per case.

| item | bound |
|---|---|
| cases T | up to 100000 |
| N | up to 100000 |
| answer | up to about 2 * 10^9, while N*(N+1)/2 reaches 5 * 10^9 |

Sample:

```
2
3
4
```

Output:

```
Case 1: 2
Case 2: 4
```

## Idea

Every unordered pair either has gcd 1 or gcd greater than 1. The coprime pairs are `(1,1)` plus, for each `k` from 2 to N, the `phi(k)` values `x < k` coprime to `k`. So the answer is `N*(N+1)/2 - (1 + sum(phi(k), k=2..N))`. A totient sieve fills `phi`, one prefix sum fills `coprime`, and each case is then O(1).

## Why It Works

1. For `k > 1`, the number of `x` in `[1, k-1]` with `gcd(x, k) = 1` is exactly `phi(k)`, so unordered coprime pairs with larger element `k` number `phi(k)`.
2. Adding `(1,1)` gives `1 + sum(phi(k), k=2..N)` coprime unordered pairs.
3. `N*(N+1)/2` counts all unordered pairs with repetition, so subtracting the coprime ones leaves exactly the pairs with gcd greater than 1.
4. The total exceeds 32 bits (`5 * 10^9` at N = 100000), so the arithmetic is done in `long long`.

| term | meaning |
|---|---|
| `phi[k]` | Euler totient of k |
| `coprime[n]` | 1 + sum of phi(k) for k = 2..n |

## Code

```cpp
  for (int prime = 2; prime <= LIMIT; ++prime) {
    if (phi[prime] != prime) continue;
    for (int multiple = prime; multiple <= LIMIT; multiple += prime) {
      phi[multiple] -= phi[multiple] / prime;
    }
  }
```

```cpp
    long long pairs = static_cast<long long>(n) * (n + 1) / 2;
    std::printf("Case %d: %lld\n", index, pairs - coprime[n]);
```

## Complexity

| phase | time | space |
|---|---|---|
| totient sieve | O(LIMIT log log LIMIT) | O(LIMIT) |
| prefix sums | O(LIMIT) | O(LIMIT) |
| each test case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | LIMIT log log LIMIT + T |
| space | O(LIMIT) |
