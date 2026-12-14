# QN01 - XOR Game (SPOJ)

<https://www.spoj.com/problems/QN01/>

## Problem

Given an array of n integers, find the contiguous block whose XOR is maximum, then print that value and the 1-based endpoints of the block, preferring the lexicographically smallest pair on ties.

Input: one test case. The first line is n; the second line holds n integers.

Output: two lines, the maximum XOR value, then the pair `i j` with a single space.

| item | bound |
|---|---|
| n | 0 to 1000 |
| a_i | 0 to 10^9 |
| time | 1 s |
| memory | 1536 MB |
| source | 50000 B |

Sample:

```
1
4
```

Output:

```
4
1 1
```

## Idea

The XOR of a block is the XOR of two prefixes: `prefix[right] ^ prefix[left - 1]`. So the task is to pick the pair of prefix values with maximum XOR, breaking ties by the smallest index pair.

With n at most 1000 there are at most about 500000 blocks, so the program tries every (left, right) pair and keeps the best triple.

## Why It Works

1. XOR cancels itself: `a[left] ^ ... ^ a[right]` equals `prefix[right] ^ prefix[left - 1]`.
2. Every pair `left <= right` maps to exactly one non-empty block, and every block maps back to one pair.
3. The loops visit pairs in lexicographic order (left ascending, then right ascending), and a candidate replaces the best only when it is strictly larger, so the first pair reaching the maximum survives.
4. The sentinel `bestLeft == 0` accepts the first pair even when its XOR is zero, which covers all-zero arrays and n = 0.

| term | meaning |
|---|---|
| `prefixXor[k]` | XOR of the first k values |
| `current` | XOR of the block `[left, right]` |
| `bestLeft == 0` | no candidate stored yet |
| `bestXor` | maximum XOR seen so far |

Worked example with `1 2 3`: prefixes are 0, 1, 3, 0. Blocks give 1, 3, 0, 2, 1, 3 in lexicographic order. The maximum 3 appears first at (1, 2), so the output is `3` and `1 2`.

## Code

Prefix table, one XOR per position:

```cpp
    prefixXor[index] = prefixXor[index - 1] ^ value;
```

Full pair scan, ordered so ties keep the smallest pair:

```cpp
  for (int left = 1; left <= elementCount; left++) {
    for (int right = left; right <= elementCount; right++) {
      unsigned int current = prefixXor[right] ^ prefixXor[left - 1];
      if (bestLeft == 0 || current > bestXor) {
```

Output:

```cpp
  std::printf("%u\n%d %d\n", bestXor, bestLeft, bestRight);
```

## Complexity

| phase | time | space |
|---|---|---|
| prefix table | O(n) | O(n) |
| pair scan | O(n^2) | O(1) |

| measure | Big O |
|---|---|
| time | O(n^2) |
| space | O(n) |

For n = 1000 the scan checks about 500000 blocks, well inside the 1 s limit.
