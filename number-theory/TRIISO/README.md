## Problem

An isosceles triangle has equal sides `S` and an even base `b`; the height over that base must be an integer. For each of up to 10^4 values `S < 10^6` print `YES` if such a triangle exists, else `NO`. Sample: `S = 5` gives `YES` (base 6, height 4), `S = 8` gives `NO`.

## Idea

The height bisects the base, so with `k = b/2` and height `h` the condition is `k^2 + h^2 = S^2` with `k, h >= 1`. Thus `S` must be the hypotenuse of a right triangle with integer legs.

That happens exactly when `S` has a prime factor `p ≡ 1 (mod 4)`:

- If `p | S` and `p ≡ 1 (mod 4)`, then `p = a^2 + b^2`, so the triple `(a^2 - b^2, 2ab, a^2 + b^2)` has hypotenuse `p`; scaling by `S/p` gives legs `k, h` with hypotenuse `S`.
- If `k^2 + h^2 = S^2`, the primitive triple underlying it has hypotenuse `m^2 + n^2`, whose odd prime factors are all `1 (mod 4)`, so `S` has one too.

A sieve up to 10^6 marks every multiple of each prime `p ≡ 1 (mod 4)`; each query is a table lookup.

## Why It Works

1. The base is even, so `k = b/2` is an integer, and `h` integral means `S^2` is a sum of two positive squares.
2. Every prime `p ≡ 1 (mod 4)` is a sum of two squares, and scaling a triple keeps integer legs, so a `1 (mod 4)` factor of `S` yields a valid `(k, h, S)`.
3. Conversely every integer right triangle with hypotenuse `S` descends to a primitive triple whose hypotenuse `m^2 + n^2` divides `S`, and every odd prime of `m^2 + n^2` is `1 (mod 4)`.
4. Hence the two conditions coincide, and the sieve answers them in constant time per case.

## Code

Sieve marking multiples of primes `1 (mod 4)`:

```cpp
  for (int value = 2; value < limit; value++) {
    if (composite[value]) continue;
    if (value % 4 == 1) {
      for (int multiple = value; multiple < limit; multiple += value) happy[multiple] = true;
    }
    for (long long multiple = 1LL * value * value; multiple < limit; multiple += value) {
      composite[multiple] = true;
    }
  }
```

Per-case answer:

```cpp
    bool possible = side >= 2 && side < limit && happy[side];
    printf("%s\n", possible ? "YES" : "NO");
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | O(M log log M) | O(M) |
| one case | O(1) | O(1) |
| all cases | O(M log log M + T) | O(M) |

Big O: time O(M log log M + T) with M = 10^6, space O(M).
