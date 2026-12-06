# AIBOHP — Aibohphobia (SPOJ)

https://www.spoj.com/problems/AIBOHP

## Problem

A string is a palindrome when it reads the same forward and backward. Given a string S (ASCII letters and digits, no whitespace), find the minimum number of characters to insert anywhere in S to turn it into a palindrome.

| Property | Value |
|----------|-------|
| Input | First line: t (number of test cases). Then t lines, each a string S. |
| Output | One integer per case: minimum insertions needed. |
| Length of S | ≤ 6100 |
| Time limit | 8 s |
| Source limit | 30000 B |

### Sample

Input:

```
1
fft
```

Output:

```
1
```

Explanation: Inserting one character `t` before `fft` gives `tfft`, a palindrome.

## Idea

A palindrome and its reverse are the same string. Inserting a character into S is the inverse of deleting a character from one side of the match: the minimum insertions needed equals the length of S minus the length of its longest subsequence that already forms a palindrome on its own. That longest palindromic subsequence (LPS) is found by aligning S against its reverse and computing the longest sequence of matches — the classic longest common subsequence (LCS) between S and reverse(S). The DP table grows as O(N²) in time but needs only two rows in memory, because each cell looks at its left, above, and above-left neighbor.

## Why It Works

1. Inserting a character into S is the mirror of deleting a character from the corresponding position in the palindrome-building process. A character that already matches its counterpart needs no insertion; an unmatched character forces one insertion.
2. The longest subsequence common to S and reverse(S) picks out the characters that already sit in the correct mirrored positions. No insertion is needed for those characters.
3. The remaining characters — those not part of the LPS — each need one insertion to pair them with a matching character on the opposite side. So answer = N − LCS(S, reverse(S)).

### Worked example

S = `fft`, reverse(S) = `tff`. The LCS matrix (showing only the two-row progression):

| i | S[i-1] | rev index | dp |
|---|---|---|---|
| 1 | f | 1(t):0 2(f):1 3(f):1 | prev = [0,0,1,1] |
| 2 | f | 1(t):0 2(f):2 3(f):2 | prev = [0,0,2,2] |
| 3 | t | 1(t):1 2(f):2 3(f):2 | prev = [0,1,2,2] |

LCS = 2 (the subsequence `ff`), answer = 3 − 2 = 1. Insert `t` at the front.

## Code

```cpp
int previousRow[6110];
int currentRow[6110];
char input[6110];
```
Two DP rows and the input buffer. 6110 is one past the max length 6100.

```cpp
    for (int revIndex = 0; revIndex <= stringLength; ++revIndex) {
      previousRow[revIndex] = 0;
    }
```
Zero-initialize the first row. LCS against an empty reverse string yields 0.

```cpp
    for (int strIndex = 1; strIndex <= stringLength; ++strIndex) {
      for (int revIndex = 1; revIndex <= stringLength; ++revIndex) {
        if (input[strIndex - 1] == input[stringLength - revIndex]) {
          currentRow[revIndex] = previousRow[revIndex - 1] + 1;
        } else {
          currentRow[revIndex] = max(currentRow[revIndex - 1], previousRow[revIndex]);
        }
      }
      swap(previousRow, currentRow);
    }
```
Align S (forward) against S (reverse). When the characters match, extend the diagonal; otherwise take the better of left and above. Swap rows after each forward character.

```cpp
    int longestCommon = previousRow[stringLength];
    printf("%d\n", stringLength - longestCommon);
```
The last cell holds LCS length. Subtract from N to get the minimum insertions.

## Complexity

| Phase | Time | Space |
|-------|------|-------|
| LCS between S and reverse(S) | O(N²) | O(N) |
| Total | O(N²) | O(N) |

N is at most 6100, so the DP runs at most 37 million iterations — well within the 8 s limit. A full N × N table would take 149 MB of memory; the two-row approach uses about 48 KB.