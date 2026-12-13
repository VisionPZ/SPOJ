# FACTMUL - Product of factorials (SPOJ)

<https://www.spoj.com/problems/FACTMUL/>

## Problem

Compute `1! * 2! * ... * n!` modulo `109546051211` for a single integer n.

| item | bound |
|---|---|
| n | 1 to 10000000 |
| modulus | 109546051211 |
| time limit | 1 s |
| source limit | 50000 B |

Sample:

```
5
```

Output:

```
34560
```

## Idea

Keep two running values: `factorial = i!` and `product = 1! * ... * i!`, both reduced modulo `m = 109546051211`. The modulus factors as `186583 * 587117`, both prime. From `i = 186583` on, `product` is divisible by `186583`; from `i = 587117` on it is also divisible by `587117`, hence `product = 0` and every later step keeps it zero, so the loop stops. Each multiplication is done in `unsigned __int128` because `m * m` is about `1.2 * 10^22`, far above the 64-bit range.

## Why It Works

1. `i! = (i-1)! * i`, so after step i, `factorial` is `i! mod m` by induction.
2. `product` after step i is `1! * ... * i! mod m` because each step multiplies the previous product by the new `i!`.
3. `m = 186583 * 587117` is squarefree. For `i >= 186583`, `i!` contains the prime `186583`; for `i >= 587117`, it also contains `587117`, so `product` is divisible by both primes and therefore by `m`.
4. Divisibility by `m` is preserved under multiplication, so once `product` is zero it stays zero and the remaining iterations change nothing.
5. `unsigned __int128` holds the exact product of two residues below `m`, so the modulo is applied to an exact value.

| term | meaning |
|---|---|
| `factorial` | `i! mod m` |
| `product` | `1! * ... * i! mod m` |

## Code

```cpp
  for (long long i = 1; i <= n && product != 0; ++i) {
    factorial = static_cast<unsigned long long>(
        static_cast<unsigned __int128>(factorial) * static_cast<unsigned long long>(i) % mod);
    product = static_cast<unsigned long long>(
        static_cast<unsigned __int128>(product) * factorial % mod);
  }
```

```cpp
  const unsigned long long mod = 109546051211ULL;
```

## Complexity

| phase | time | space |
|---|---|---|
| one run | O(min(n, 587117)) | O(1) |

| measure | Big O |
|---|---|
| time | at most 587117 modular multiplications |
| space | constant |
