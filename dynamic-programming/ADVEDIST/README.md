# ADVEDIST - Advanced Edit Distance (SPOJ)

<https://www.spoj.com/problems/ADVEDIST/>

## Problem

Each line holds two non-empty words of at most 1000 lowercase letters; compute the edit distance that allows insert, modify, remove and the swap of two adjacent characters. Lines repeat until the terminator `* *`.

| item | bound |
|---|---|
| word length | 1 to 1000 |
| alphabet | 26 lowercase letters |
| time limit | 22.25 s |
| source limit | 50000 B |

Sample:

```
pantera aorta
zero zero
* *
```

Output:

```
4
0
```

## Idea

The simple DP that adds only the transposition of the last two characters computes the optimal string alignment, which is not the Damerau-Levenshtein distance: a swap can interact with other edits over a longer span. The exact distance uses the Lowrance-Wagner recurrence: the ordinary substitution, deletion and insertion candidates plus a transposition candidate anchored at the last occurrence of each character in the other word.

## Why It Works

1. `table[i+1][j+1]` is the minimum cost to turn the first `i` letters of S into the first `j` letters of T.
2. The first three candidates cover the last operation being a match or substitution, a deletion, or an insertion.
3. Let `i1` be the last position of `T[j-1]` in S before `i` and `j1` the last position of `S[i-1]` in T before `j`. A final transposition aligns those two letters, transforms the prefixes optimally, deletes the `i-i1-1` letters between them and inserts the `j-j1-1` letters between them, at total cost `table[i1][j1] + (i-i1-1) + 1 + (j-j1-1)`.
4. Every optimal edit script ends in one of these operations, so the minimum over all candidates is exact.
5. The last-occurrence arrays are updated row by row, so each cell is filled in constant time.

## Code

```cpp
  while (std::scanf("%1000s %1000s", firstWord, secondWord) == 2) {
    if (firstWord[0] == '*' && secondWord[0] == '*') break;
```

```cpp
        int cost = 1;
        if (firstWord[i - 1] == secondWord[j - 1]) {
          cost = 0;
          lastInSecond = j;
        }
        int best = table[i][j] + cost;
        best = std::min(best, table[i + 1][j] + 1);
        best = std::min(best, table[i][j + 1] + 1);
        best = std::min(best, table[i1][j1] + (i - i1 - 1) + 1 + (j - j1 - 1));
```

## Complexity

| phase | time | space |
|---|---|---|
| one pair | O(n*m) | O(n*m) |
| whole input | O(sum of n*m) | O(1002*1002) |

| measure | Big O |
|---|---|
| time | quadratic in the word length |
| space | O(n*m) for the DP table |
