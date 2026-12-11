# BANDW - Black and White (SPOJ)

<https://www.spoj.com/problems/BANDW/>

## Problem

Chips in a line, each black or white, can be flipped in any contiguous group per move. For each pair of equal-length strings S (initial) and T (objective), both up to 500 letters, print the minimum number of moves, ending at `* *`.

| item | bound |
|---|---|
| length | up to 500 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
BBNBBNBBBB NNNNNBBNNB
BNBNB NBNBN
BNBN NBNB
B B
* *
```

Output:

```
3
1
1
0
```

## Idea

Compare S and T position by position, getting a binary difference string. A move flips a contiguous range, which toggles a contiguous range of that string, and the minimum number of moves is the number of maximal runs of 1.

## Why It Works

1. A range flip changes exactly the positions in the range, so the problem is to zero the difference string by range toggles.
2. Each toggle can remove at most one run of 1s (it can merge or split runs, never reduce the count by more than one), so at least one move per run is needed.
3. Flipping each run exactly once achieves that bound.

| term | meaning |
|---|---|
| `differs` | S and T disagree at this position |
| `runs` | number of maximal true-runs |

## Code

```cpp
    for (int index = 0; index < length; index++) {
      const bool differs = initial[index] != objective[index];
      if (differs && !inside) runs++;
      inside = differs;
    }
    std::printf("%d\n", runs);
```

## Complexity

| phase | time | space |
|---|---|---|
| one pair | O(length) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input size |
| space | O(1) |
