# BVAAN - Blessing (SPOJ)

<https://www.spoj.com/problems/BVAAN/>

## Problem

Given two strings of lowercase letters and an integer K, find a common subsequence of exactly K characters with the maximum sum of ASCII values, and print 0 when no such subsequence exists.

| item | bound |
|---|---|
| cases t | up to 50 |
| length of each string | 1 to 100 |
| K | 1 to 100 |

Sample:

```
2
asdf
asdf
3
anandi
jagya
3
```

Output:

```
317
0
```

## Idea

Dynamic programming over prefixes: `best[i][j][k]` is the maximum happiness of a common subsequence of length `k` built from the first `i` characters of the first string and the first `j` characters of the second. A state is either inherited by skipping a character, or extended by matching the two current characters. `-1` marks a length that cannot be reached, and the answer is the length-K state for the full strings, clamped to 0.

## Why It Works

1. Any common subsequence either does not use the last character of the first prefix, does not use the last character of the second prefix, or ends with a matched pair of equal characters.
2. The three transitions are exactly those cases, and the match transition adds the ASCII value of the shared character to a best length `k-1` solution.
3. Skipping never loses a solution, so the table holds the optimum for every prefix pair and every length.
4. A length-K subsequence exists only if the final state is reachable; otherwise `-1` is printed as 0.

| term | meaning |
|---|---|
| `best` | maximum happiness per prefix pair and length |
| `-1` | length unreachable with these prefixes |

## Code

```cpp
          int best = std::max(previous[column][picked], current[column - 1][picked]);
          if (equal && previous[column - 1][picked - 1] >= 0) {
            best = std::max(best, previous[column - 1][picked - 1] + value);
          }
          current[column][picked] = best;
```

```cpp
    int answer = previous[secondSize][length];
    std::printf("%d\n", answer > 0 ? answer : 0);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(\|b1\| · \|b2\| · K) | O(\|b2\| · K) |

| measure | Big O |
|---|---|
| time | product of the two lengths and K |
| space | one rolling row of prefix states |
