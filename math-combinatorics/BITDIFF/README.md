# BITDIFF - Bit Difference (SPOJ)

<https://www.spoj.com/problems/BITDIFF/>

## Problem

For each test case, sum the bit differences over all pairs of array elements and print it modulo 10000007 as `Case X: Y`.

| item | bound |
|---|---|
| cases T | up to 100 |
| N | up to 10000 |
| values | 32-bit integers |
| time limit | 0.5 s |

Sample:

```
1
4
3 2 1 4
```

Output:

```
Case 1: 22
```

## Idea

Bit difference is the popcount of the xor of a pair, so every bit contributes independently. If `ones` of the N values have bit b set, then `ones * (N - ones)` unordered pairs differ at that bit, and each such pair appears twice among the ordered pairs, giving `2 * ones * (N - ones)`. Sum that over the 32 bits and reduce modulo 10000007.

## Why It Works

1. `popcount(x ^ y)` counts exactly the positions where x and y differ, so the total is the sum of the per-bit contributions.
2. At bit b, a pair differs exactly when one element has the bit and the other does not: `ones * (N - ones)` choices.
3. The statement counts every ordered pair, so each differing unordered pair is counted twice: `2 * ones * (N - ones)`.
4. Values are read as signed 32-bit integers and reinterpreted as `uint32_t`, so negative values contribute their two's complement bits.

## Code

```cpp
      std::uint32_t bits = static_cast<std::uint32_t>(value);
      while (bits != 0) {
        int bit = __builtin_ctz(bits);
        ones[bit]++;
        bits &= bits - 1;
      }
```

```cpp
    long long total = 0;
    for (int bit = 0; bit < 32; bit++) {
      total += 2 * ones[bit] * (elementCount - ones[bit]);
    }
    std::printf("Case %d: %d\n", caseIndex, static_cast<int>(total % 10000007));
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(32 * N) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1) |
