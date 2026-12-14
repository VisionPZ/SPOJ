# DIVISION - Divisibility (SPOJ)

<https://www.spoj.com/problems/DIVISION/>

## Problem

Read n values until EOF, each with 1 ≤ n < 2×10^18. For every n, count the decimal numbers whose binary form has length n (leading zeros allowed) and which are divisible by 3, and print the count modulo 1000000007.

Sample input:

```
1
2
```

Sample output:

```
1
2
```

## Idea

An n-bit binary string with leading zeros allowed is exactly a number in [0, 2^n−1], so the answer is the number of multiples of 3 in that range: ⌊(2^n−1)/3⌋+1. Since 2^n ≡ 1 (mod 3) for even n and 2^n ≡ 2 (mod 3) for odd n, this is (2^n+2)/3 for even n and (2^n+1)/3 for odd n. Modulo the prime 1000000007, divide by 3 by multiplying with 3^(p−2).

## Why It Works

1. Padding a binary form to length n is a bijection between [0, 2^n−1] and n-bit strings, so leading zeros change nothing.
2. The multiples of 3 in [0, 2^n−1] are 0, 3, …, 3·⌊(2^n−1)/3⌋, which gives ⌊(2^n−1)/3⌋+1 numbers.
3. 2^n mod 3 is 1 for even n and 2 for odd n, so 2^n+2 (even n) or 2^n+1 (odd n) is exactly divisible by 3 and its integer quotient is the count.
4. 3 is invertible modulo 1000000007, so (2^n+c)·3^(−1) mod p equals ((2^n+c)/3) mod p.

| term | meaning |
|---|---|
| `length` | n, the binary length |
| `powerOfTwo` | 2^n modulo 1000000007 |
| `addend` | 2 for even n, 1 for odd n |
| `inverseThree` | 3^(p−2) modulo 1000000007 |

## Code

```cpp
unsigned long long modularPower(unsigned long long base, unsigned long long exponent) {
  unsigned long long result = 1;
  base %= MODULUS;
  while (exponent > 0) {
    if ((exponent & 1ULL) != 0ULL) {
      result = result * base % MODULUS;
    }
    base = base * base % MODULUS;
    exponent >>= 1;
  }
  return result;
}
```

```cpp
    const unsigned long long powerOfTwo = modularPower(2, length);
    const unsigned long long addend = (length % 2 == 0) ? 2 : 1;
    const unsigned long long numerator = (powerOfTwo + addend) % MODULUS;
    std::printf("%llu\n", numerator * inverseThree % MODULUS);
```

## Complexity

| phase | time | space |
|---|---|---|
| one value | O(log n) | O(1) |
| whole input | O(total values · log n) | O(1) |

| measure | Big O |
|---|---|
| time | O(log n) per value |
| space | O(1) |
