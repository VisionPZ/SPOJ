# MZVRK - Whirligig (SPOJ)

<https://www.spoj.com/problems/MZVRK/>

## Problem

The whirligig of a number keeps the rightmost 1 of its binary form and every digit to its right: 6 = 110 has whirligig 10 = 2, and 40 = 101000 has whirligig 1000 = 8. Given A and B, output the sum of the whirligigs of all numbers in [A, B].

| item | bound |
|---|---|
| A, B | 1 ≤ A ≤ B ≤ 10^15 |
| answer | fits in a signed 64-bit integer |

Sample:

```
176 177
```

Output:

```
17
```

## Idea

The whirligig of n is the largest power of two dividing n, `n & -n`. Define the prefix `S(n) = sum of n & -n for n in [1, n]`. A number has 2-adic valuation exactly k when it is divisible by 2^k but not by 2^(k+1), so there are `n/2^k - n/2^(k+1)` of them, each contributing 2^k. The answer is `S(B) - S(A-1)`.

## Why It Works

1. Removing the digits left of the rightmost 1 leaves that 1 followed by zeros, which is the largest power of two dividing n.
2. In [1, n] the count of numbers divisible by 2^k is `n/2^k`; subtracting `n/2^(k+1)` keeps exactly the numbers whose largest power is 2^k.
3. Summing `2^k` times that count over every k gives S(n), and every k above `log2(n)` contributes zero.
4. S is a prefix sum, so `S(B) - S(A-1)` sums exactly the range [A, B].
5. The statement guarantees the result fits in 64 bits, and each partial term fits as well since it is at most n.

| term | meaning |
|---|---|
| `whirligigTotal(limit)` | S(limit) |
| `bit` | 2^k |
| `first - 1` | everything before the range |

## Code

```cpp
  for (long long bit = 1; bit <= limit; bit <<= 1) {
    total += bit * (limit / bit - limit / (bit << 1));
  }
```

```cpp
  std::printf("%lld\n", whirligigTotal(last) - whirligigTotal(first - 1));
```

## Complexity

| phase | time | space |
|---|---|---|
| one prefix sum | O(log B) | O(1) |
| whole input | O(log B) | O(1) |
