# SPCS - Gopu And Palindromes (SPOJ)

<https://www.spoj.com/problems/SPCS/>

## Problem

A "cool operation" takes a substring whose characters are all equal and shrinks it to any positive length: `bbb` may become `b`, `bb` or stay `bbb`. It may be applied any number of times. For each string decide whether it can become a palindrome and print `YES` or `NO`.

| item | bound |
|---|---|
| test cases | 1 <= T <= 100 |
| string length | 1 <= \|s\| <= 100000 |
| alphabet | lowercase `a`-`z` |
| source limit | 50000 bytes |
| time limit | 1s |
| memory limit | 1536 MB |

Sample:

```
5
aba
aabaaa
aabbba
aaab
abca
```

Output:

```
YES
YES
YES
NO
NO
```

## Idea

Compress every string into its maximal runs, keeping only the run letters. An operation never changes that letter sequence: it shortens one run, every run keeps at least one character, and adjacent runs hold different letters, so runs never disappear or merge. The run sequence of any palindrome is symmetric, and conversely a palindromic run sequence can be turned into a palindrome by cutting each symmetric pair of runs to the smaller of the two lengths. So the answer is `YES` exactly when the run letters form a palindrome.

## Why It Works

1. A cool operation acts inside one maximal run, because a substring of equal characters cannot cross a boundary between two different letters.
2. The new length lies in `[1, L]` when the old one was `L` (the statement allows a reduction of at most `L - 1`), so each run survives with at least one character and the run letters are invariant.
3. Run-length encoding commutes with reversal, so a palindrome has a symmetric run letter sequence; a `YES` answer therefore needs palindromic run letters.
4. If run letters `r[0..k-1]` are palindromic, assign each run the length `min(c[i], c[k-1-i])`, which is at least 1; symmetric runs then have equal lengths and the whole string is a palindrome.
5. Building the run letters is one pass over the string, and the two-pointer comparison checks the palindrome property exactly; `%100000s` bounds each read to the statement's maximum length.

## Code

```cpp
        int count = 0;
        for (int i = 0; text[i] != '\0'; ++i) {
            if (i == 0 || text[i] != text[i - 1]) runs[count++] = text[i];
        }
```

```cpp
        bool ok = true;
        for (int i = 0, j = count - 1; i < j; ++i, --j) {
            if (runs[i] != runs[j]) {
                ok = false;
                break;
            }
        }
        puts(ok ? "YES" : "NO");
```

```cpp
        if (scanf("%100000s", text) != 1) return 1;
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(\|s\|) | O(\|s\|) |
| whole input | O(total length) | O(longest string) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | linear in the longest string |
