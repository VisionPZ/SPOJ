# SUMSUM - Enjoy Sum with Operations (SPOJ)

<https://www.spoj.com/problems/SUMSUM/>

## Problem

An array of N values below 10^8 (N <= 100000) supports two queries:

| query | meaning |
|---|---|
| `1 x i` | set the i-th value to x (0 <= x <= 10^8) |
| `2 Op i1 i2` | sum of `a[p] Op a[q]` over all pairs i1 <= p < q <= i2, with Op one of XOR, OR, AND |

Sample:

```
4 3
10 20 30 40
2 OR 1 3
1 0 1
2 OR 1 3
```

Output:

```
90
80
```

A range of one element has no pairs, so its answer is 0.

## Idea

Fix a bit b and let c be how many of the L elements in the range have that bit set. A pair contributes 2^b exactly when the operation keeps the bit:

| Op | pairs with bit b set | formula |
|---|---|---|
| XOR | one set, one clear | `c * (L - c)` |
| AND | both set | `c * (c - 1) / 2` |
| OR | at least one set | `L * (L - 1) / 2 - (L - c) * (L - c - 1) / 2` |

So only the per-bit ones counts of a range are needed. Values are below 10^8 < 2^27, so 27 bits suffice, and 27 Fenwick trees (counts of bit b stored side by side per index) give those counts with point updates and prefix sums in O(27 log N).

## Why It Works

1. Every value, including x = 10^8, fits in bits 0..26, so no operation result has a higher bit.
2. `sum over pairs of (a Op b) = sum over bits b of 2^b * (pairs whose result has bit b)`, because each pair's value is the sum of its set bits.
3. For a fixed bit the pair count depends only on c and L, and the three formulas above count exactly the pairs where XOR has one set bit, AND has two, and OR has at least one.
4. A Fenwick prefix gives the ones count of any range as `prefix(i2) - prefix(i1 - 1)`; a point assignment changes each bit's count by `new bit - old bit` along the update path.

| term | meaning |
|---|---|
| `L` | range length `i2 - i1 + 1` |
| `c` | number of range elements with bit b set |
| `totalPairs` | `L * (L - 1) / 2` |

## Code

```cpp
        for (int bit = 0; bit < BITS; bit++) {
          long long ones = high[bit] - low[bit];
          long long zeroes = length - ones;
          long long pairs;
          if (operation[0] == 'X') {
            pairs = ones * zeroes;
          } else if (operation[0] == 'A') {
            pairs = ones * (ones - 1) / 2;
          } else {
            pairs = totalPairs - zeroes * (zeroes - 1) / 2;
          }
          answer += pairs << bit;
        }
```

```cpp
        for (int node = index; node <= elementCount; node += node & -node) {
          for (int bit = 0; bit < BITS; bit++) {
            fenwick[node][bit] += delta[bit];
          }
        }
```

## Complexity

| measure | Big O |
|---|---|
| build | O(27 * N) |
| point update | O(27 * log N) |
| range query | O(27 * log N) |
| space | O(27 * N) |

| phase | time | space |
|---|---|---|
| one query | O(27 log N) | O(1) extra |
