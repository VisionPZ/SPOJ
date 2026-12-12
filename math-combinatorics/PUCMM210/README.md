# PUCMM210 - A Simple Problem (SPOJ)

<https://www.spoj.com/problems/PUCMM210/>

## Problem

f(n) = 1^3 + 2^3 + ... + n^3. For each of T queries n <= 10^6 output f(1) + f(2) + ... + f(n) modulo 1000000003.

| item | bound |
|---|---|
| cases T | 100000 |
| n | 1 to 1000000 |
| modulus | 1000000003 |

Sample:

```
3
2
10
3
```

Output:

```
10
7942
46
```

## Idea

f(n) is the square of the n-th triangular number, so the answer is the prefix sum of those squares. Precompute every prefix value modulo 1000000003 once up to 10^6, then answer each query by one table lookup.

## Why It Works

1. The sum of the first n cubes equals the square of the n-th triangular number: 1^3 + ... + n^3 = (n(n+1)/2)^2.
2. Sums and products can be reduced modulo 1000000003 at every step, so each term is (triangular mod p)^2 mod p.
3. The table P[k] = (P[k-1] + f(k)) mod p stores exactly the required summatory value for every legal n.
4. A reduced factor is below 10^9+3, so its product is below 10^18, well inside signed 64-bit range.

## Code

```cpp
    std::vector<long long> prefix(static_cast<size_t>(limit) + 1, 0);
    for (int k = 1; k <= limit; ++k) {
        long long triangular = static_cast<long long>(k) * (k + 1) / 2;
        long long term = triangular % mod * (triangular % mod) % mod;
        prefix[k] = (prefix[k - 1] + term) % mod;
    }
```

```cpp
        std::printf("%lld\n", prefix[n]);
```

## Complexity

| phase | time | space |
|---|---|---|
| precomputation | O(10^6) | O(10^6) |
| all queries | O(T) | O(1) |
