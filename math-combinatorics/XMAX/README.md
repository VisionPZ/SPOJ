# XMAX - Maximum XOR subset (SPOJ)

<https://www.spoj.com/problems/XMAX/>

## Problem

Given N integers, find the maximum XOR of any subset (the empty subset counts, so 0 is always reachable).

| item | bound |
|---|---|
| N | up to 100000 |
| a_i | 1 to 10^18 |

Sample:

```
3
1
2
4
```

Output:

```
7
```

## Idea

Build a linear basis over GF(2): each value is reduced by the existing basis vectors from the highest bit down, and a value that still has a leading bit is inserted there. The maximum subset XOR is then the greedy answer over the basis from the top bit down.

## Why It Works

1. The basis spans exactly the same set of XOR combinations as the input, because each insert only replaces a value by that value XOR a combination of earlier values.
2. Each basis vector has a distinct leading bit, so the vectors are independent and there is one per reachable pivot.
3. Walking bits from high to low and taking `answer ^ basis[bit]` whenever it increases the answer fixes the highest differing bit, which no later lower-bit choice can undo.
4. Values are below 2^60, so unsigned 64-bit arithmetic holds every XOR exactly.

| term | meaning |
|---|---|
| `basis[bit]` | vector whose highest set bit is `bit` |
| `answer` | best XOR reachable so far |

## Code

Reduction and insertion of one value:

```cpp
    for (int bit = 63; bit >= 0; bit--) {
      if (((value >> bit) & 1ULL) == 0) continue;
      if (basis[bit] == 0) {
        basis[bit] = value;
        break;
      }
      value ^= basis[bit];
    }
```

Greedy maximum over the basis:

```cpp
  unsigned long long answer = 0;
  for (int bit = 63; bit >= 0; bit--) {
    if ((answer ^ basis[bit]) > answer) answer ^= basis[bit];
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| build basis | O(N * 64) | O(64) |
| greedy answer | O(64) | O(1) |

| measure | Big O |
|---|---|
| time | O(N log A) |
| space | O(log A) |
