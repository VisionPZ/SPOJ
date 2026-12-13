# SUMMATION - Sum of all subsequence sums (SPOJ)

<https://www.spoj.com/problems/SUMMATION/>

## Problem

For each test array, add up the sums of all its subsequences (the empty one contributes 0) modulo 100000007, printing `Case X: Y`.

| item | bound |
|---|---|
| cases T | 1 to 10 |
| n | 1 to 1000 |
| values | 1 to 1000000000 |
| modulus | 100000007 |

Sample:

```
2
3
1 2 3
3
4 1 2
```

Output:

```
Case 1: 24
Case 2: 28
```

## Idea

An array of n elements has 2^n subsequences and each position belongs to exactly half of them, so every element appears 2^(n-1) times in the grand total:

total = (a1 + ... + an) * 2^(n-1) mod 100000007.

The element sum is at most 1000 * 10^9 = 10^12, so it fits in a 64-bit integer; the power is computed by binary exponentiation modulo the same modulus.

## Why It Works

1. Fixing one position i, the remaining n-1 positions can be chosen freely, so i is present in exactly 2^(n-1) subsequences.
2. Summing over all subsequences and swapping the two sums, the grand total is sum over i of a_i * 2^(n-1).
3. Reducing a 64-bit total modulo 100000007, multiplying by 2^(n-1) reduced modulo 100000007, and reducing again gives the same residue because modular reduction commutes with addition and multiplication.
4. Binary exponentiation reaches 2^(n-1) in at most 10 squarings for n <= 1000.
5. The largest intermediate product is (100000006)^2 < 2^63, so no overflow occurs in signed 64-bit arithmetic.

| term | meaning |
|---|---|
| `total` | sum of the array elements |
| `elementCount` | n |
| `kMod` | 100000007 |

## Code

```cpp
long long power(long long base, long long exponent) {
  long long result = 1;
  base %= kMod;
  while (exponent > 0) {
    if (exponent & 1) result = result * base % kMod;
    base = base * base % kMod;
    exponent >>= 1;
  }
  return result;
}
```

```cpp
    long long answer = total % kMod * power(2, elementCount - 1) % kMod;
    std::printf("Case %d: %lld\n", caseIndex, answer);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n + log n) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input size |
| space | O(1) |
