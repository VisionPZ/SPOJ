# OAE - Even number of zeroes (SPOJ)

<https://www.spoj.com/problems/OAE/>

## Problem

Count the n-character digit strings over `0`-`9` that contain an even number of
zeroes, modulo 314159.

| item | bound |
|---|---|
| cases t | up to 50 |
| n | 1 to 1000000 |
| modulus | 314159 |

Sample:

```
2
2
1
```

Output:

```
82
9
```

## Idea

Track the parity of the zero count. A position is either a zero (1 choice) or one
of the nine non-zero digits (9 choices), so with `E(n)` and `O(n)` the counts of
strings of length n having an even or odd number of zeroes:

```
E(n) = 9*E(n-1) + O(n-1),   O(n) = 9*O(n-1) + E(n-1),   E(0) = 1, O(0) = 0
```

The closed form is `E(n) = (10^n + 8^n) / 2`. Since the modulus is odd, halving
modulo 314159 is multiplying by `(314159 + 1) / 2 = 157080`, and `10^n`, `8^n` are
computed by binary exponentiation.

## Why It Works

1. Every string of length n is a string of length n-1 plus one digit; appending a
   zero flips the parity, appending any of the nine other digits keeps it, which is
   exactly the two recurrences above.
2. The same count by binomial sum over an even number of zeroes is
   `sum over even k of C(n,k) * 9^(n-k) = ((9+1)^n + (9-1)^n) / 2`.
3. `2 * 157080 = 314160 ≡ 1 (mod 314159)`, so multiplying by 157080 is exact
   division by 2 in modular arithmetic; no rounding is involved.
4. Every intermediate product is below `314159^2 < 2^63`, so 64-bit arithmetic is
   exact, and binary exponentiation needs only O(log n) multiplications.

## Code

```cpp
int modularPower(int base, int exponent) {
  long long result = 1;
  long long factor = base;
  while (exponent > 0) {
    if ((exponent & 1) != 0) {
      result = result * factor % kModulus;
    }
    factor = factor * factor % kModulus;
    exponent >>= 1;
  }
  return static_cast<int>(result);
}
```

```cpp
    long long evenZeroes = modularPower(10, length) + modularPower(8, length);
    evenZeroes %= kModulus;
    std::printf("%lld\n", evenZeroes * kHalf % kModulus);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log n) | O(1) |
| whole input | O(t log n) | O(1) |
