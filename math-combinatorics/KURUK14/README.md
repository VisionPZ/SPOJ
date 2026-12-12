# KURUK14 - Genie Sequence (SPOJ)

<https://www.spoj.com/problems/KURUK14/>

## Problem

A Genie Sequence is an ordering of a bag of numbers where every element states how many elements stand before it or after it. For each case, decide whether such an ordering exists.

Position `i` (0-based) has `i` elements before it and `N-1-i` after it, so a value `v` placed there must satisfy `v == i` or `v == N-1-i`.

| item | bound |
|---|---|
| cases T | 1 to 20 |
| N | 2 to 1000 |
| values | 1 to 1000 |
| time limit | 0.100 s |
| source limit | 50000 B |

Sample:

```
1
4
1 3 3 2
```

Output:

```
YES
```

The witness is `3 1 2 3`.

## Idea

Positions `i` and `N-1-i` accept exactly the same two values, `i` and `N-1-i`. They form one mirrored pair that needs exactly two values from `{i, N-1-i}`, so their combined frequency must be two. An odd length leaves a middle position that is its own mirror and needs exactly one copy of its index. Any value outside `0..N-1` fits no position and rejects the case.

## Why It Works

1. Seat `i` accepts a value only when it equals `i` or `N-1-i`, so the assignment graph splits into independent mirrored pairs plus one middle seat for odd `N`.
2. Each pair is a complete 2x2 component: any two values from the pair serve both seats, and one value is never enough for two seats.
3. The middle seat has a single possible value, so it needs exactly one copy.
4. A value outside `0..N-1` has no seat at all, which makes the case impossible.
5. Counting frequencies and testing each pair is therefore equivalent to a perfect matching between values and seats.

| term | meaning |
|---|---|
| `frequency` | how often each in-range value appears in the case |
| `possible` | whether the case can still be a genie sequence |
| `left` | lower index of the mirrored pair under test |

## Code

**Reading a case.** Every `scanf` result is checked, and out-of-range values reject the case instead of indexing the table.

```cpp
      if (std::scanf("%d", &value) != 1) return 0;
      if (value < 0 || value >= length) {
        possible = false;
      } else {
        frequency[value]++;
      }
```

**Checking mirrored pairs.** Each pair must hold exactly two values, and the middle of an odd length exactly one.

```cpp
    for (int left = 0; possible && left < length / 2; left++) {
      if (frequency[left] + frequency[length - 1 - left] != 2) {
        possible = false;
      }
    }
    if (possible && length % 2 == 1 && frequency[length / 2] != 1) {
      possible = false;
    }
```

**Answer.** One line per case.

```cpp
    std::printf(possible ? "YES\n" : "NO\n");
```

## Complexity

| phase | time | space |
|---|---|---|
| reading a case | O(N) | O(N) |
| pair checks | O(N) | O(1) |
| whole input | O(sum of N) | O(max N) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(N) |

No ordering is ever constructed; only the counts matter.
