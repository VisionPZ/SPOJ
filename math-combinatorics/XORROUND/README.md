# XORROUND - XOR Round (SPOJ)

<https://www.spoj.com/problems/XORROUND/>

## Problem

A cyclic array `A` of `N` numbers. One XOR round replaces every element by the XOR of itself, its previous element and its next element, all simultaneously. Given `K` rounds, print the final array.

| item | bound |
|---|---|
| cases T | up to 50 |
| N | 3 to 500 |
| K | 1 to 1000000000 |
| values Ai | 0 to 1000000000 |

Sample:

```
2
3 1
1 2 3
5 100
1 11 111 1111 11111
```

Output:

```
0 0 0
11117 101 1075 12127 12081
```

## Idea

One round is the linear map `A -> (I + S + S^-1) A` over GF(2) per bit, where `S` is the cyclic shift. In the ring `GF(2)[x]/(x^N - 1)` this is multiplication by `1 + x + x^(N-1)`, so `K` rounds multiply by `(1 + x + x^(N-1))^K`. Binary exponentiation with cyclic bitset convolution computes that polynomial in `O(N^2/64 log K)`, then one pass applies it to the array.

## Why It Works

1. XOR is addition in GF(2), so the round map is linear and bit-independent.
2. A cyclic shift satisfies `S^N = 1`, hence polynomials in `S` live in `GF(2)[x]/(x^N - 1)`.
3. Repeating a linear map `K` times is taking its `K`-th power, and binary exponentiation computes that power with `O(log K)` polynomial multiplications.
4. Multiplying by a polynomial with 0/1 coefficients is a XOR of rotated copies, which the bitset convolution performs exactly.
5. Applying the resulting polynomial `P` gives `B[i] = XOR over j with P[j]=1 of A[(i-j) mod N]`, the same map expressed on the array.

| term | meaning |
|---|---|
| `N` | circular length of the array |
| `K` | number of simultaneous XOR rounds |
| `resultBits` | bitmask of the final kernel polynomial |

## Code

```cpp
void multiply(unsigned long long* destination, const unsigned long long* left,
              const unsigned long long* right) {
  clearBits(destination);
  for (int bit = 0; bit < n; bit++) {
    if (getBit(right, bit)) rotateXor(destination, left, bit);
  }
}
```

```cpp
    long long exponent = rounds;
    while (exponent > 0) {
      if (exponent & 1) {
        multiply(scratchBits, resultBits, baseBits);
        for (int index = 0; index < wordCount; index++) resultBits[index] = scratchBits[index];
      }
      multiply(scratchBits, baseBits, baseBits);
      for (int index = 0; index < wordCount; index++) baseBits[index] = scratchBits[index];
      exponent >>= 1;
    }
```

```cpp
      int value = 0;
      for (int bit = 0; bit < n; bit++) {
        if (getBit(resultBits, bit)) value ^= values[(index - bit + n) % n];
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| polynomial power | O(N^2/64 log K) | O(N/64) |
| array application | O(N^2) | O(N) |
| one test case | O(N^2 log K / 64) | O(N) |

| measure | Big O |
|---|---|
| time | quadratic in N, logarithmic in K |
| space | O(N) |
