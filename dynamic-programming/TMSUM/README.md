# TMSUM - The Maximize Sum (SPOJ)

<https://www.spoj.com/problems/TMSUM/>

## Problem

A set S of n integers must be split into pairwise disjoint subsets of size 1 or 2 that cover every element. A singleton contributes its value, a pair contributes the product of its two values, and the total is the sum of those contributions. Maximize the total.

| item | bound |
|---|---|
| cases T | up to 100 |
| n | up to 100 |
| values | -10000 to 10000 |

Sample:

```
2
6
1 2 3 4 5 6
3
1 2 3
```

Output:

```
45
7
```

## Idea

Sort the values ascending. For four sorted values a ≤ b ≤ c ≤ d, pairing neighbours (a,b) and (c,d) is never worse than the crossed pairings (a,c)+(b,d) or (a,d)+(b,c), in every sign combination, because the differences factor as

- `(ab + cd) - (ac + bd) = (a - d)(b - c)`
- `(ab + cd) - (ad + bc) = (a - c)(b - d)`

so there is an optimal partition in which every pair joins two neighbours of the sorted order. Then a DP decides, left to right, whether the current element stays single or is paired with its predecessor.

## Why It Works

1. Uncrossing any two pairs of a partition into adjacent pairs never lowers the sum, and a pair that spans a singleton or another pair can be exchanged the same way, so the DP covers an optimal partition.
2. `best[i]` is the best total for the first i+1 sorted values; the last element is either a singleton (`best[i-1] + v[i]`) or paired with `v[i-1]` (`best[i-2] + v[i-1]*v[i]`), which are exactly the two possibilities.
3. A pair product reaches `10^8` and the total reaches `5*10^9` per case, so all sums use signed 64-bit integers.
4. `gen.py` checks the DP against an exhaustive partition search on hundreds of small random sets and mixes negatives, zeros and extremes in the judge files.

## Code

```cpp
    std::sort(values, values + elementCount);
```

```cpp
      long long single = best[index - 1] + values[index];
      long long pair = values[index - 1] * values[index];
      if (index >= 2) pair += best[index - 2];
      best[index] = std::max(single, pair);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n log n) | O(n) |
| all cases | O(T n log n) | O(n) |
