# NUMTHEO01 — Mad Mod (SPOJ)

<https://www.spoj.com/problems/NUMTHEO01/>

## Problem

Restated in one line: for each query, print the remainder of a factorial divided by a modulus.

Input starts with the query count `t`. Each of the next `t` lines holds the factorial index `n` and the modulus `x`, and one line of output answers that query with `n! mod x`.

| item | bound |
|---|---|
| queries `t` | 1 to 15 |
| factorial index `n` | `< 8388700` |
| modulus `x` | `< 10^15` |
| judge limit | 4000 ms, 1536 MB |

A 15-digit remainder times an 8-digit factor passes the 64-bit range, so a plain 64-bit product wraps before the remainder is taken.

Sample input and output:

```
3
5 7
10 231
1 1
```

```
1
21
0
```

The sample asks for `5! mod 7 = 120 mod 7 = 1`, then `10! mod 231 = 21`, then `1! mod 1 = 0`.

## Idea

Two shortcuts remove most of the work. When the index is zero the answer is `1 mod x`. When the index is at least the modulus, the modulus appears among the factors of the factorial, so the answer is `0`.

The remaining case multiplies the factors `2 .. n` one at a time and reduces after every factor. The product uses Montgomery multiplication, which replaces the slow 128-bit remainder with two 64-bit multiplies, one add and a shift. The factor counter is kept in Montgomery form as well, so it advances with a single addition instead of a fresh conversion.

An even modulus is split into a power of two `2^s` and an odd part `u`. The `2^s` remainder comes from a bit mask, the odd part uses Montgomery multiplication, and a Chinese remainder step joins the two results into one remainder below `x`.

The full cost is `O(t * min(n, x))` time with `O(1)` extra memory. For the stated bounds that is at most 15 * 8388699 multiply steps.

## Why It Works

1. `n >= x` means the modulus `x` is one of the factors inside `1 * 2 * ... * n`, so `x` divides `n!` and the remainder is `0`.
2. `n = 0` gives `0! = 1`, and `1 mod x` is `0` only when `x = 1`.
3. Montgomery multiplication keeps every value below `x` and returns `(leftValue * rightValue) / 2^64 mod x` with `negatedInverse` as `-x^-1 mod 2^64`. The modulus stays below `2^50`, so the 128-bit accumulator cannot overflow.
4. The factor counter starts at the Montgomery form of `2` and adds the Montgomery form of `1` on every step. Montgomery form is linear, so this tracks `montgomery(factor)` exactly, and one conditional subtract keeps it below `x`.
5. A running product of `0` stays `0`, so the loop stops as soon as the modulus divides the partial factorial.
6. For an even modulus `x = 2^s * u`, a value below `x` is fixed by its remainder modulo `2^s` and modulo `u`. `twoPowerRemainder` gives the first part, `factorialRemainderForOddModulus` gives the second, and `powerInverse` supplies the CRT coefficient.

Key identifiers in the program:

| term | meaning |
|---|---|
| `factorialIndex` | factorial upper bound `n` |
| `modulusValue` | divisor `x` |
| `productMontgomery` | running `k! mod x` in Montgomery form |
| `factorMontgomery` | current factor in Montgomery form |
| `inverseNegated` | `-x^-1 mod 2^64` used by the reduction |
| `oddPart` | largest odd divisor of `x` |
| `powerOfTwo` | largest power of two that divides `x` |
| `twoRemainder` | `n! mod 2^s` |
| `oddRemainder` | `n! mod u` |
| `multiplierValue` | coefficient that joins the two parts |

Worked trace for the sample query `10 231`. The running product visits `2, 6, 24, 120, 720`, and then `720 mod 231 = 27`. The last four factors give `27 * 7 = 189`, `189 * 8 = 1512 mod 231 = 126`, `126 * 9 = 1134 mod 231 = 210`, and `210 * 10 = 2100 mod 231 = 21`, which matches the expected output.

## Code

**Montgomery reduction.** One 128-bit product, one wrap multiply by `negatedInverse`, and one conditional subtract replace a 128-bit remainder.

```cpp
static uint64_t montgomeryMultiply(uint64_t leftValue, uint64_t rightValue,
                                   uint64_t modulusValue,
                                   uint64_t inverseNegated) {
  unsigned __int128 accumulator =
      static_cast<unsigned __int128>(leftValue) * rightValue;
  uint64_t wrapFactor = static_cast<uint64_t>(accumulator) * inverseNegated;
  accumulator += static_cast<unsigned __int128>(wrapFactor) * modulusValue;
  uint64_t reduced = static_cast<uint64_t>(accumulator >> 64);
  return reduced >= modulusValue ? reduced - modulusValue : reduced;
}
```

**Constant-time exits and the even-modulus split.** Zero index, single modulus and an index at least the modulus are answered before any loop runs.

```cpp
  if (modulusValue <= 1ULL) {
    return 0ULL;
  }
  if (factorialIndex == 0ULL) {
    return 1ULL % modulusValue;
  }
  if (factorialIndex >= modulusValue) {
    return 0ULL;
  }
  uint64_t oddPart = modulusValue;
  uint64_t powerOfTwo = 1ULL;
  int twoCount = 0;
  while ((oddPart & 1ULL) == 0ULL) {
    oddPart >>= 1;
    powerOfTwo <<= 1;
    twoCount++;
  }
```

**The factorial loop for an odd modulus.** The factor counter advances in Montgomery form, and the loop leaves as soon as the product reaches zero.

```cpp
  for (uint64_t factor = 2ULL; factor <= factorialIndex; factor++) {
    productMontgomery = montgomeryMultiply(productMontgomery, factorMontgomery,
                                           modulusValue, inverseNegated);
    if (productMontgomery == 0ULL) {
      return 0ULL;
    }
    factorMontgomery += oneMontgomery;
    if (factorMontgomery >= modulusValue) {
      factorMontgomery -= modulusValue;
    }
  }
```

**Chinese remainder join.** `powerInverse` is `(2^s)^-1 mod u`, found by repeated multiplication with the inverse of two.

```cpp
  uint64_t halfInverse = (oddPart + 1ULL) / 2ULL;
  uint64_t powerInverse = 1ULL;
  for (int step = 0; step < twoCount; step++) {
    powerInverse = static_cast<uint64_t>(
        (static_cast<unsigned __int128>(powerInverse) * halfInverse) % oddPart);
  }
  uint64_t gap = oddRemainder % oddPart;
  uint64_t shifted = twoRemainder % oddPart;
  gap = (gap + oddPart - shifted) % oddPart;
  uint64_t multiplierValue = static_cast<uint64_t>(
      (static_cast<unsigned __int128>(gap) * powerInverse) % oddPart);
  return twoRemainder + powerOfTwo * multiplierValue;
```

## Complexity

| metric | cost |
|---|---|
| time per query | `O(min(n, x))` multiply steps |
| time overall | `O(t * min(n, x))` |
| space | `O(1)` |

Each query multiplies at most `min(n, x)` factors, and every factor costs a constant number of 64-bit operations. The two shortcuts turn many queries into constant time. Memory is a fixed input buffer plus a 128 KiB output buffer.
