# MNNITAR - Arya Rage (SPOJ)

<https://www.spoj.com/problems/MNNITAR/>

## Problem

The exponacci sequence is `g(0) = 1` and `g(n) = 2^f(n-1)` for `n > 0`, where `f` is the Fibonacci sequence with `f(0) = 1`, `f(1) = 1`, `f(n) = f(n-1) + f(n-2)`. For each query `n`, print `g(n) mod 1000000007`.

| item | bound |
|---|---|
| cases T | up to 2000 |
| n | 0 to 10^15 (does not fit in int) |
| modulus | 1000000007 |
| judge limit | 1000 ms, 1536 MB, 50000 B source |

Sample input:

```
2
3
5
```

Sample output:

```
4
32
```

## Idea

Golu's `f(k)` is the standard Fibonacci number `F(k+1)` with `F(0) = 0`, `F(1) = 1`, so the exponent for query `n` is `F(n)` and even `g(0) = 1 = 2^F(0)` fits. Since the modulus is prime and `2` is coprime to it, Fermat's theorem lets the exponent be reduced modulo `1000000006`. Fast doubling computes `F(n) mod 1000000006` in `O(log n)`, and binary exponentiation raises `2` to that residue.

## Why It Works

1. `f(k) = F(k+1)` follows from the shared recurrence and the starting pair `1, 1` against `1, 2`.
2. `2^(p-1) ≡ 1 (mod p)` for the prime `p = 1000000007`, so `2^e mod p` depends only on `e mod (p-1)`.
3. The doubling identities `F(2k) = F(k)(2F(k+1) - F(k))` and `F(2k+1) = F(k)^2 + F(k+1)^2` hold over any modulus, so they compute the exponent residue exactly.
4. Binary exponentiation then evaluates `2^residue mod p`, and the residue stays below `10^9 + 6`.

| term | meaning |
|---|---|
| `fibPair` | fast doubling returning `F(n)` and `F(n+1)` modulo `m` |
| `powmod` | modular binary exponentiation |
| `mulmod` | 128-bit product reduced modulo `m` |

## Code

**Fast doubling.** Halving the index and rebuilding the pair keeps the exponent computation logarithmic.

```cpp
void fibPair(long long n, long long m, long long &value, long long &next) {
  if (n == 0) {
    value = 0;
    next = 1 % m;
    return;
  }
  long long half, halfNext;
  fibPair(n >> 1, m, half, halfNext);
  long long even = mulmod(half, (2 * halfNext % m - half + m) % m, m);
  long long odd = (mulmod(half, half, m) + mulmod(halfNext, halfNext, m)) % m;
  if (n & 1) {
    value = odd;
    next = (even + odd) % m;
  } else {
    value = even;
    next = odd;
  }
}
```

**Binary exponentiation.** The base is squared per bit and multiplied into the result on set bits.

```cpp
long long powmod(long long base, long long exponent, long long m) {
  long long result = 1 % m;
  base %= m;
  while (exponent > 0) {
    if (exponent & 1) result = mulmod(result, base, m);
    base = mulmod(base, base, m);
    exponent >>= 1;
  }
  return result;
}
```

**Driver.** Each query reduces the Fibonacci exponent modulo `MOD - 1`, then powers `2`.

```cpp
    long long n;
    if (std::scanf("%lld", &n) != 1) return 0;
    long long fibonacci, next;
    fibPair(n, EXP_MOD, fibonacci, next);
    std::printf("%lld\n", powmod(2, fibonacci, MOD));
```

## Complexity

| phase | time | space |
|---|---|---|
| one query | O(log n) | O(log n) stack |
| all queries | O(T log n) | O(log n) stack |

| measure | Big O |
|---|---|
| time | O(T log n) |
| space | O(log n) |

The product of two residues stays below `10^18`, so the intermediate values fit in 64 bits and are computed in 128 bits.
