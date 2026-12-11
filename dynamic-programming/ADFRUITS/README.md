# ADFRUITS - Advanced Fruits (SPOJ)

<https://www.spoj.com/problems/ADFRUITS/>

## Problem

For each pair of names (up to 100 letters each, until EOF) print a shortest string that contains both as subsequences. Any shortest answer is accepted.

| item | bound |
|---|---|
| name length | up to 100 |
| judge | special judge, any shortest answer |

## Idea

Compute the LCS table of the two names, then walk it backwards from the bottom-right corner, emitting a character at each step, and reverse. The result is a shortest common supersequence of length `n + m - LCS`.

## Why It Works

1. A common supersequence of length L corresponds to an alignment of the two strings, and the maximum number of aligned equal characters is the LCS.
2. The shortest length is therefore `n + m - LCS`.
3. The backtrack emits exactly one character per step and shares equal characters, achieving that length.
4. Reversing the collected characters gives the forward string.

| term | meaning |
|---|---|
| `table[i][j]` | LCS of the prefixes |
| `result` | collected characters, reversed at the end |

## Code

```cpp
    while (i > 0 && j > 0) {
      if (first[i - 1] == second[j - 1]) {
        result.push_back(first[i - 1]);
        i--;
        j--;
      } else if (table[i - 1][j] >= table[i][j - 1]) {
        result.push_back(first[--i]);
      } else {
        result.push_back(second[--j]);
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one pair | O(n m) | O(n m) |

| measure | Big O |
|---|---|
| time | O(n m) per pair |
| space | O(n m) |
