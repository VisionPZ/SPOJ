# HOMEW — Homework (SPOJ)

<https://www.spoj.com/problems/HOMEW/>

## Problem

For each integer N, write √N as A√B with A as large as possible. The input holds several N on separate lines, ending with -1, and the output holds one `A B` line per value.

| Item | Bound |
|---|---|
| N | 1 to 10^18 |
| Terminator | -1 |
| Judge limit | 51.85 s, 1536 MB, 50000 B source |

The sample input:

```
180
17
1000000000000000000
-1
```

The sample output:

```
6 5
1 17
1000000000 1
```

## Idea

Pull perfect squares out of a number the way you pull pairs out of a prime factorization: every prime that appears an even number of times leaves the root. So factor N, and for each prime with exponent e move `p^(e div 2)` outside. The leftover `B = N / A^2` is square-free.

Trial division up to √N needs 10^9 steps for a prime near 10^18, too slow. The program uses Miller-Rabin to recognize primes and Pollard rho to split composites, then recurses on the pieces. A 64-bit product is reduced with `__int128`, so no overflow hides a wrong answer.

Each split costs about `O(N^(1/4))` expected steps for a composite factor, and primality costs a dozen modular powers. The recursion ends after at most 60 prime factors.

The takeaway: square extraction is a factorization problem, and rho turns 10^18 from impossible into milliseconds.

## Why It Works

1. If `N = product of p^e`, then `N = A^2 * B` with `A = product of p^(e div 2)` and `B = product of p^(e mod 2)`.
2. Every representation `√N = A√B` with integer A corresponds to a square divisor `A^2` of N, so the largest A is exactly the product of the floor halves of the exponents.
3. Miller-Rabin with the seven-base set is deterministic for all 64-bit values, so a prime is never split and a composite is never declared prime.
4. Pollard rho finds a nontrivial divisor of any composite in expected `O(p^(1/2))` iterations, where p is its smallest prime factor.
5. Recursing on both halves terminates because each call shrinks the value.
6. `__int128` holds the 128-bit product of two 64-bit values, so the reduction modulo N is exact.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `exponent` | how many times a prime divides N |
| `integerPart` | A, product of `p^(exponent div 2)` |
| `rootPart` | B, `N div A^2`, always square-free |
| `isPrime` | deterministic Miller-Rabin for 64-bit values |
| `pollardRho` | finds one nontrivial divisor |

The table names the pieces of the factorization.

A script trace for two sample values follows:

```
N=180 factors {2: 2, 3: 2, 5: 1}
  A = product of p^(e div 2) = 6
  B = N div A^2 = 5
N=1000000000000000000 factors {2: 18, 5: 18}
  A = product of p^(e div 2) = 1000000000
  B = N div A^2 = 1
```

Each exponent halves into the outer part, and the odd remainder stays inside.

## Code

**Exact modular arithmetic.** The 128-bit product avoids 64-bit overflow.

```cpp
static U64 multiplyMod(U64 left, U64 right, U64 modulus) {
    return (U64)((__uint128_t)left * right % modulus);
}
```

```cpp
static U64 powerMod(U64 base, U64 exponent, U64 modulus) {
    U64 result = 1;
    base %= modulus;
    while (exponent > 0) {
        if (exponent & 1) result = multiplyMod(result, base, modulus);
        base = multiplyMod(base, base, modulus);
        exponent >>= 1;
    }
    return result;
}
```

A modular power costs `O(log exponent)` multiplications, and each multiplication is exact.

**Primality.** Seven bases decide every 64-bit value.

```cpp
    static const U64 bases[] = {2, 325, 9375, 28178, 450775, 9780504, 1795265022};
    for (U64 base : bases) {
        if (base % value == 0) continue;
        U64 witness = powerMod(base, oddPart, value);
        if (witness == 1 || witness == value - 1) continue;
        bool composite = true;
        for (int round = 1; round < shift; ++round) {
            witness = multiplyMod(witness, witness, value);
            if (witness == value - 1) {
                composite = false;
                break;
            }
        }
        if (composite) return false;
    }
    return true;
```

The odd part and the shift come from stripping powers of two. One witness of compositeness rejects the value immediately.

**Factor splitting.** Pollard rho walks a pseudo-random sequence until a gcd exposes a divisor.

```cpp
        while (divisor == 1) {
            slow = (multiplyMod(slow, slow, value) + constant) % value;
            fast = (multiplyMod(fast, fast, value) + constant) % value;
            fast = (multiplyMod(fast, fast, value) + constant) % value;
            divisor = gcd(slow > fast ? slow - fast : fast - slow, value);
        }
```

The fast pointer moves twice per round, so a cycle is detected with a gcd. A constant that fails is incremented and retried.

**Square extraction.** Sorted primes group equal factors.

```cpp
        while (index < primes.size()) {
            size_t end = index;
            while (end < primes.size() && primes[end] == primes[index]) ++end;
            U64 exponent = U64(end - index);
            for (U64 step = 0; step < exponent / 2; ++step) integerPart *= primes[index];
            index = end;
        }
        U64 rootPart = value / (integerPart * integerPart);
```

Each group contributes its prime once per pair. The inner part is the exact quotient, so `A * A * B == N` always holds.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read | `O(digits)` | `O(1)` |
| Primality tests | `O(log N)` modular powers | `O(1)` |
| Pollard rho | `O(N^(1/4))` expected | `O(log N)` |
| Grouping | `O(factors log factors)` | `O(factors)` |

The table shows where the expected cost comes from.

| Measure | Big O |
|---|---|
| Time | `O(N^(1/4))` expected per composite |
| Space | `O(log N)` |

Trial division to √N is 10^9 steps at the bound, which is why rho matters.
