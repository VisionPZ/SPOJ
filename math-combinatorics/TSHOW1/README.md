# TSHOW1 - Amusing Numbers (SPOJ)

<https://www.spoj.com/problems/TSHOW1/>

## Problem

Amusing numbers consist only of digits 5 and 6, listed increasingly: 5, 6, 55, 56, 65, 66, ... For each rank k up to 10^15 print the k-th amusing number.

| item | bound |
|---|---|
| cases N | several |
| k | 1 to 10^15 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
1
5
```

Output:

```
5
65
```

## Idea

There are `2^L` amusing numbers of length L. Subtract blocks of sizes 2, 4, 8, ... until the rank fits in the current block. Within a block the order is lexicographic on {5, 6}, which is exactly binary order with 5 < 6, so write `rank - 1` as an L-bit binary number and map 0 to 5 and 1 to 6.

## Why It Works

1. Amusing numbers of a fixed length are ordered like the binary numbers 0..2^L - 1 with digits relabeled, because 5 < 6 matches 0 < 1.
2. Blocks are disjoint and sorted by length, so subtracting earlier blocks gives the in-block rank.
3. The rank fits 10^15 within about 50 bits, so 64-bit arithmetic is enough.

| term | meaning |
|---|---|
| `rank` | remaining in-block rank, 1-based |
| `length` | number of digits |
| `index` | rank - 1, read as bits |

## Code

```cpp
    const unsigned long long index = rank - 1;
    for (unsigned long long bit = length; bit > 0; bit--) {
      std::printf("%c", ((index >> (bit - 1)) & 1) ? '6' : '5');
    }
    std::printf("\n");
```

## Complexity

| phase | time | space |
|---|---|---|
| one rank | O(log k) | O(1) |

| measure | Big O |
|---|---|
| time | O(N log k) |
| space | O(1) |
