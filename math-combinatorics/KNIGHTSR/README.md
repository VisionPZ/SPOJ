# KNIGHTSR - The Knights of the Round Circle (SPOJ)

<https://www.spoj.com/problems/KNIGHTSR/>

## Problem

Knights enter a circle one at a time and challenge the knight standing there; the weaker of the two leaves. For each c (1 ≤ c ≤ 10000) compute the average number of times the knight of the circle is replaced, printed with exactly two decimals, until a terminating 0.

| item | bound |
|---|---|
| c | 1 to 10000 |
| cases per file | terminated by 0 |

Sample:

```
3
1000
0
```

Output:

```
With 3 competitors, a Jedi Knight will be replaced approximately 0.83 times.

With 1000 competitors, a Jedi Knight will be replaced approximately 6.49 times.

```

## Idea

Only the relative strength order matters, so the c knights form a uniformly random permutation. A replacement happens exactly when a challenger is stronger than every knight seen so far, so the number of replacements is the number of left-to-right maxima minus one. The expected number of left-to-right maxima of a random permutation is the harmonic number H(c) = 1 + 1/2 + ... + 1/c, hence the answer is H(c) - 1.

## Why It Works

1. The first knight is always a record, and each later position k is a record exactly when it holds the maximum of the first k values, which has probability 1/k.
2. By linearity of expectation the expected number of records is the sum of those probabilities, H(c).
3. Every record after the first is one replacement of the circle knight, and no other knight of the circle ever leaves, so the expected replacements are H(c) - 1.
4. All H(c) up to 10000 are precomputed once, so each case is a single table lookup and a formatted print.

## Code

```cpp
  for (int knights = 1; knights <= 10000; knights++) {
    harmonic[knights] = harmonic[knights - 1] + 1.0 / knights;
  }
```

```cpp
    std::printf(
        "With %d competitors, a Jedi Knight will be replaced approximately "
        "%.2f times.\n\n",
        competitors, harmonic[competitors] - 1.0);
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute | O(10000) | O(10000) |
| per case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(10000 + input size) |
| space | O(10000) |
