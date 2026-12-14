# RIVALS - Rivals (SPOJ)

<https://www.spoj.com/problems/RIVALS/>

## Problem

Two points moving on the integer grid from (0, 0) to (X, Y), one step right or up at a time. Count the distinct paths, modulo 1000000007.

| item | bound |
|---|---|
| cases T | up to 1000 |
| X, Y | 0 to 1000000 |

Sample:

```
3
1 3
2 4
5 3
```

Output:

```
4
15
56
```

## Idea

Every path is a sequence of X right steps and Y up steps, so the count is the binomial coefficient C(X+Y, X). Precompute factorials and inverse factorials up to the largest X+Y seen, then answer each query with `fact[n] * inv_fact[x] * inv_fact[y]` modulo 1e9+7.

## Why It Works

1. A path of length X+Y is fixed by which X of its steps are horizontal, giving C(X+Y, X) paths.
2. 1000000007 is prime and 2 is at most 10^6, so no factorial up to 2*10^6 is divisible by the modulus and every inverse exists.
3. Fermat's little theorem gives `inv_fact[n] = fact[n]^(p-2)`, and the descending recurrence fills the rest.
4. Multiplying by both inverse factorials cancels the arrangements of the horizontal and vertical steps separately.

| term | meaning |
|---|---|
| `fact` | factorial modulo p |
| `inv_fact` | modular inverse factorial |
| `limit` | largest X+Y over the input |

## Code

```cpp
    for (int i = 1; i <= limit; ++i) fact[i] = fact[i - 1] * i % MOD;
    inv_fact[limit] = modpow(fact[limit], MOD - 2);
    for (int i = limit; i >= 1; --i) inv_fact[i - 1] = inv_fact[i] * i % MOD;
```

```cpp
        long long answer = fact[n] * inv_fact[xs[i]] % MOD * inv_fact[ys[i]] % MOD;
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute | O(max X+Y) | O(max X+Y) |
| each query | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(max(X+Y) + T) |
| space | O(max(X+Y)) |
