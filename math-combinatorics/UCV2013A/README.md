# UCV2013A - Counting Ids (SPOJ)

<https://www.spoj.com/problems/UCV2013A/>

## Problem

Count the identifiers of a language with an alphabet of N characters where an identifier has length 1 to L, modulo 1000000007. Several test cases per file, ended by `0 0`.

| item | bound |
|---|---|
| N | 1 to 65535 |
| L | 1 to 100000 |
| terminator | `0 0` |

Sample:

```
2 3
128 32
0 0
```

Output:

```
14
792805767
```

## Idea

Identifiers of length k number N^k, so the answer is the geometric sum `N + N^2 + ... + N^L`. Evaluate it in closed form: `N * (N^L - 1) / (N - 1)`, with the division replaced by multiplication by the modular inverse of `N - 1`. `N = 1` is the single case where the inverse does not exist, and there the sum is L.

## Why It Works

1. Each of the L positions holds any of N characters, so there are exactly N^k ids of length k.
2. The lengths are disjoint, so the table size is the sum of N^k for k from 1 to L.
3. The geometric identity `N * (N^L - 1) / (N - 1)` equals that sum for every N other than 1.
4. The modulus 1000000007 is prime and N - 1 is between 1 and 65534, so it is invertible and Fermat gives its inverse as `(N - 1)^(p - 2)`.
5. For N = 1 every length contributes exactly one id, so the sum is L.

## Code

```cpp
long long power(long long base, long long exponent) {
  long long result = 1;
  base %= kMod;
  while (exponent > 0) {
    if (exponent % 2 == 1) result = result * base % kMod;
    base = base * base % kMod;
    exponent /= 2;
  }
  return result;
}
```

```cpp
      answer = n % kMod * ((power(n, l) - 1 + kMod) % kMod) % kMod;
      answer = answer * power(n - 1, kMod - 2) % kMod;
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(log L) | O(1) |

| measure | Big O |
|---|---|
| time | logarithmic in L per case |
| space | O(1) |
