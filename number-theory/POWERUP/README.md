# POWERUP - Power up (SPOJ)

<https://www.spoj.com/problems/POWERUP/>

## Problem

The input is a sequence of lines, each holding three integers a, b and c with 0 <= a, b, c <= 2^31 - 1, terminated by the line `-1 -1 -1`. For every line print a^(b^c) modulo 1000000007, where 0^0 is defined as 1.

Sample input:

```
2 2 2
3 4 5
-1 -1 -1
```

Sample output:

```
16
763327764
```

## Idea

The answer is a two-level power: first e = b^c, then a^e modulo p = 1000000007. Since p is prime, Fermat's theorem says a^(p-1) == 1 (mod p) whenever p does not divide a, so the huge exponent only has to be known modulo p-1. Compute e = b^c mod (p-1) with binary exponentiation, then a^(e mod (p-1)) mod p with a second binary exponentiation of a mod p.

Two exact special cases remain. If b = 0 and c > 0 then the real exponent is 0 and the result is 1 for every a, including a = 0 because 0^0 = 1. If a is a multiple of p and the exponent is positive, the result is 0.

## Why It Works

1. For p = 1000000007 prime and a not divisible by p, a^(p-1) == 1 (mod p), so a^(b^c) == a^(b^c mod (p-1)) (mod p).
2. Binary exponentiation computes b^c mod (p-1) in O(log c) multiplications, and the same routine computes the outer power in O(log p).
3. b^c = 0 exactly when b = 0 and c > 0; that branch returns 1, matching x^0 = 1 for x = 0 as the statement requires.
4. When a is divisible by p the base is 0 modulo p, so any positive exponent gives 0.

## Code

```cpp
long long power(long long base, long long exponent, long long modulus) {
  base %= modulus;
  long long result = 1;
  while (exponent > 0) {
    if ((exponent & 1LL) != 0LL) {
      result = result * base % modulus;
    }
    base = base * base % modulus;
    exponent >>= 1;
  }
  return result;
}
```

```cpp
    if (b == 0 && c > 0) {
      answer = 1;
    } else {
      long long reduced = a % MOD;
      if (reduced == 0) {
        answer = 0;
      } else {
        long long exponent = power(b, c, MOD - 1);
        answer = power(reduced, exponent, MOD);
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one line | O(log c + log p) | O(1) |
| whole input | O(n (log c + log p)) | O(1) |
