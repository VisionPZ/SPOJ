# INCPOWK - Increasing Powers of K (SPOJ)

<https://www.spoj.com/problems/INCPOWK/>

## Problem

For a base K, S_K is the increasing sequence of all positive integers that are a power of K or a sum of distinct powers of K - exactly the numbers whose base-K representation uses only the digits 0 and 1. Given K and N, print the N-th term of S_K.

| item | bound |
|---|---|
| cases T | 1 to 10^4 |
| K | 3 to 9 |
| N | 1 to 10^200 |
| judge limit | 4.333 s, 1536 MB, 50000 B source |

Sample:

```
8
3 4
3 100
4 3
5 12
6 7
7 239
8 17
9 500
```

Output:

```
9
981
5
150
43
958399
4097
48426822
```

## Idea

The N-th term is obtained by writing N in binary and reading that digit string as a base-K number. N has up to 201 decimal digits (665 bits), so a small hand-rolled big integer on base-10^9 limbs is used: N is divided by 2^9 repeatedly to peel off 9 bits at a time, and the answer is accumulated as `value * K^len + chunk` in decimal limbs.

## Why It Works

1. A sum of distinct powers of K has base-K digits 0 or 1, and every number with such digits is a sum of distinct powers of K.
2. Ordering subsets by their binary index orders their sums increasingly, because at the highest differing bit a set 1 contributes K^p while all lower 0-or-1 digits contribute at most K^p - 1.
3. So the subset selected by binary index N has sum equal to N's binary digits interpreted in base K.
4. Base-10^9 limbs represent every intermediate value exactly: the answer has at most 635 decimal digits, far below 128 limbs.

| term | meaning |
|---|---|
| `n` | remaining decimal value of N |
| `chunks` | 9-bit groups of N, least significant first |
| `value` | answer built in base-10^9 limbs |

## Code

```cpp
    while (!isZero(n)) {
      uint32_t remainder = divideSmall(n, 1u << kChunkBits);
      int length = kChunkBits;
      if (isZero(n)) {
        while (length > 1 && (remainder >> (length - 1)) == 0) --length;
      }
      chunks[chunkCount] = remainder;
      lengths[chunkCount] = length;
      ++chunkCount;
    }
```

```cpp
      uint32_t addend = 0;
      uint32_t place = 1;
      for (int j = 0; j < lengths[i]; ++j) {
        if (((chunks[i] >> j) & 1u) != 0) addend += place;
        place *= static_cast<uint32_t>(base);
      }
      multiplyAddSmall(value, place, addend);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(B * L) limb operations | O(1), fixed 128 limbs |
| all cases | O(T * B * L) | O(1) |

| measure | Big O |
|---|---|
| time | B = bit length of N (at most 665), L = decimal limbs of the answer (at most 71) |
| space | O(1) |
