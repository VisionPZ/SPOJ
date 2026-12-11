# IOIPALIN - Palindrome (SPOJ)

<https://www.spoj.com/problems/IOIPALIN/>

## Problem

Given a string of length N up to 5000, print the minimum number of characters to insert so it becomes a palindrome.

| item | bound |
|---|---|
| N | 3 to 5000 |
| alphabet | letters and digits, case-sensitive |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
5
Ab3bd
```

Output:

```
2
```

## Idea

The characters already forming a palindrome need no insertion, so the answer is `N - LPS`, where LPS is the longest palindromic subsequence. LPS of s equals the longest common subsequence of s and its reverse, computed with the classic O(N^2) table rolled into two rows.

## Why It Works

1. A palindromic subsequence can keep its left half as is and mirror it, so inserting the missing mirror characters gives a palindrome.
2. Conversely any palindrome containing s as a subsequence keeps at least one palindromic subsequence of s, so at least `N - LPS` insertions are needed.
3. LCS(s, reverse(s)) is exactly the LPS length.
4. Two rows of the LCS table suffice because each row depends only on the previous one.

| term | meaning |
|---|---|
| `previous`, `current` | LCS rows |
| `LPS` | `previous[N]` at the end |

## Code

```cpp
      if (text[first - 1] == text[length - second]) {
        current[second] = previous[second - 1] + 1;
      } else {
        current[second] = std::max(previous[second], current[second - 1]);
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| table | O(N^2) | O(N) |

| measure | Big O |
|---|---|
| time | O(N^2) |
| space | O(N) |
