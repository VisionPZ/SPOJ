# KOMPICI - Pals (SPOJ)

<https://www.spoj.com/problems/KOMPICI/>

## Problem

N distinct large integers are given. A pair is a pal pair when the two numbers share at least one decimal digit, in any position. Count the pal pairs.

| item | bound |
|---|---|
| N | up to 500000 |
| values | 1 to 10^18 |

Sample:

```
3
4
20
44
```

Output:

```
1
```

## Idea

Encode each number as a 10-bit mask of the digits it contains. Two numbers are pals exactly when their masks intersect, so count the opposite: pairs with disjoint masks. Let `frequency[m]` be how many numbers have mask m and let `subset[m]` be the sum of `frequency[s]` over all submasks s of m. For a number with mask m, `subset[1023 ^ m]` is the number of numbers sharing no digit with it. Summing `frequency[m] * subset[1023 ^ m]` over all masks counts every disjoint pair twice, once from each end.

## Why It Works

1. A pair is a pal pair exactly when `mask1 & mask2` is non-zero, so the non-pal pairs are the disjoint mask pairs.
2. The subset sum `subset[m]` accumulates the frequency of every mask contained in m, by adding the half without each bit once per bit.
3. Every mask disjoint from m is contained in the complement `1023 ^ m`, and every mask contained there is disjoint from m.
4. Each unordered disjoint pair is counted from both of its numbers, so halving gives the exact count, and total pairs minus that count is the answer.

## Code

```cpp
    int mask = 0;
    do {
      mask |= 1 << static_cast<int>(value % 10);
      value /= 10;
    } while (value > 0);
    frequency[mask]++;
```

```cpp
  for (int bit = 0; bit < 10; bit++) {
    for (int mask = 0; mask < 1024; mask++) {
      if (mask & (1 << bit)) subset[mask] += subset[mask ^ (1 << bit)];
    }
  }
```

```cpp
  std::printf("%lld\n", count * (count - 1) / 2 - disjoint);
```

## Complexity

| phase | time | space |
|---|---|---|
| read and mask every number | O(total digits) | O(input bytes) buffered |
| subset sums over 1024 masks | O(10 * 2^10) | O(2^10) |

| measure | Big O |
|---|---|
| time | O(total input digits + 10 * 2^10) |
| space | O(2^10) counters plus the buffered input |
