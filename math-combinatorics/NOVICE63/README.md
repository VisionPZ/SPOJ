# NOVICE63 - Special numbers (SPOJ)

<https://www.spoj.com/problems/NOVICE63/>

## Problem

An integer is special when its binary representation, read from the least significant bit to the highest set bit, contains the same number of 1 bits and 0 bits. For each query N, count the special integers in the range 1 to N inclusive.

| item | bound |
|---|---|
| cases T | up to 100 |
| N | power of two, 2 to 2^60 |
| answer | fits in 64 bits |

Sample:

```
3
8
16
32
```

Output:

```
1
4
4
```

## Idea

A special number has an even bit length `L = 2k`, exactly `k` ones and `k` zeros, and its top bit is 1. For a full length `L` there are `C(L-1, k-1)` such numbers, because the remaining `k-1` ones are placed freely among the `L-1` lower positions. All numbers shorter than N contribute a sum of these binomials. When N itself has an even bit length, the numbers of the same length that are at most N are counted with a digit scan over the bits below the top bit, adding `C(bit, missing)` for every set bit that is turned off.

## Why It Works

1. The binary representation has no leading zeros, so a number with bit length `L` and `p` ones has `L-p` zeros, and it is special exactly when `2p = L`.
2. Every `L`-bit number starts with 1, so choosing the other `k-1` ones among `L-1` positions enumerates all special numbers of that length: `C(L-1, k-1)`.
3. Every number of a shorter even length is below N, so their counts simply add.
4. For the length of N, scanning from the top bit: at each set bit of N, setting that bit to 0 and leaving the lower bits free enumerates exactly the numbers below N with that prefix, and `C(bit, missing)` counts the completions with the required number of ones; the branch equal to N is added at the end.
5. The largest term is `C(59,29)`, and the total is below `2^59`, so 64-bit unsigned arithmetic is exact.

| term | meaning |
|---|---|
| `length` | bit length of N |
| `needed` | ones still required below the top bit |
| `rest` | N with its top bit removed |

## Code

```cpp
    choose[n][0] = 1;
    for (int k = 1; k <= n; k++) {
      choose[n][k] = choose[n - 1][k - 1] + choose[n - 1][k];
    }
```

```cpp
    for (int bits = 2; bits < length; bits += 2) {
      answer += choose[bits - 1][bits / 2 - 1];
    }
```

```cpp
      for (int bit = length - 2; bit >= 0 && ones <= needed; bit--) {
        if ((rest >> bit) & 1ULL) {
          int missing = needed - ones;
          if (missing <= bit) answer += choose[bit][missing];
          ones++;
        }
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| table build | O(64^2) | O(64^2) |
| one case | O(log N) | O(1) |

| measure | Big O |
|---|---|
| time | O(64^2 + T log N) |
| space | O(64^2) |
