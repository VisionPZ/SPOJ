# UCI2009D - Digger Octaves (SPOJ)

<https://www.spoj.com/problems/UCI2009D/>

## Problem

An N x N map contains emeralds (`X`) and empty cells (`.`). An octave is a set of eight emeralds that can be collected one after another, moving North, South, West or East between consecutive emeralds. Count the octaves of each map.

| item | bound |
|---|---|
| cases T | 1 to 20 |
| N | 1 to 8 |
| map cells | at most 64 |

Sample:

```
2
3
XXX
X.X
XXX
3
XXX
XXX
XXX
```

Output:

```
1
5
```

## Idea

An octave is exactly an 8-cell set of emeralds whose induced grid graph has a Hamiltonian path. Enumerate every self-avoiding walk of eight emeralds starting from every emerald, encode the visited set as a 64-bit mask (bit `8*r+c`), and insert the mask into a `std::set`. The answer for a map is the number of distinct masks.

## Why It Works

1. Collecting an octave one emerald after another is a Hamiltonian path over its eight cells, and the walk enumeration tries every such path from every start.
2. Every enumerated walk visits eight distinct pairwise-adjacent emeralds, so every inserted mask is an octave.
3. The mask is a bijection between 8-cell sets and 64-bit keys because N <= 8, so deduplicating masks counts each octave exactly once.
4. Two different collection orders of the same octave produce the same mask and collapse to one set entry.

## Code

```cpp
  if (depth == 8) {
    octaves.insert(mask);
    return;
  }
```

```cpp
    if ((mask & bit) != 0) continue;
    walk(nextRow, nextColumn, depth + 1, mask | bit);
```

## Complexity

| phase | time | space |
|---|---|---|
| one map | O(P log S) | O(S) |
| all maps | O(T * P log S) | O(S) |

P is the number of self-avoiding walks of seven steps from every emerald (at most 64 * 2172 on a full 8 x 8 map), S is the number of distinct octave masks (at most 19734 on a full 8 x 8 map), and the set stores S 64-bit keys.

| measure | Big O |
|---|---|
| time | O(T * P log S) |
| space | O(S) |
