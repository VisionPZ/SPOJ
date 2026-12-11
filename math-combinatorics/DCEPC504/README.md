# DCEPC504 - The Indian Connection (SPOJ)

<https://www.spoj.com/problems/DCEPC504/>

## Problem

Every male member has a male child first and then a female, every female has a female child first and then a male. The first generation is one male (Rajesh). For T cases `N K`, print the gender of the K-th child of generation N (K at most 2^(N-1)).

| item | bound |
|---|---|
| cases T | up to 100 |
| N | up to 10000 |
| K | at most 2^(N-1), up to 10^15 |

## Idea

Walk K back to the root: the parent of child K is `(K+1)/2`, and an even K is a second child, which flips the gender, while an odd K keeps it. The answer is Male when the number of flips is even.

## Why It Works

1. Each member has exactly two children, so the parent index is the ceiling of K/2.
2. The first child of M is M and of F is F, so it never flips; the second child always flips.
3. Walking to generation 1 collects every flip, and the starting gender is Male.
4. Parity of the flips determines the final gender.

| term | meaning |
|---|---|
| `position` | K during the walk |
| `flips` | number of even positions passed |

## Code

```cpp
    int flips = 0;
    for (int level = generation; level >= 2; level--) {
      if (position % 2 == 0) flips++;
      position = (position + 1) / 2;
    }
    std::printf("%s\n", flips % 2 ? "Female" : "Male");
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | O(T N) |
| space | O(1) |
