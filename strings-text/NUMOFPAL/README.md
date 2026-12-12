# NUMOFPAL - Number of Palindromes (SPOJ)

<https://www.spoj.com/problems/NUMOFPAL/>

## Problem

Count every palindromic substring of a string S of length at most 1000, counting equal palindromes at different positions separately.

| item | bound |
|---|---|
| length | 1 to 1000 |

Sample input:

```
malayalam
```

Output:

```
15
```

## Idea

Every palindrome is centered either on a character (odd length) or between two characters (even length). Expand outward from each of the 2n-1 centers while the ends match, and count every successful expansion.

## Why It Works

1. A palindrome centered at a position is fixed by its radius, with matching characters symmetrically around the center.
2. Expansion stops at the first mismatch, so each counted step is exactly one palindromic substring.
3. Every palindromic substring has exactly one center, so summing over all centers counts each occurrence once.
4. With n at most 1000 the expansion performs at most about 10^6 character comparisons.

| term | meaning |
|---|---|
| `center` | middle character index, or the gap before it for even lengths |
| `left`, `right` | expanding boundaries |
| `palindromes` | total counted occurrences |

## Code

```cpp
  char text[1005];
  if (std::scanf("%1004s", text) != 1) return 0;
  const int length = static_cast<int>(std::strlen(text));
```

```cpp
    for (int left = center, right = center;
         left >= 0 && right < length && text[left] == text[right];
         left--, right++) {
      palindromes++;
    }
    for (int left = center - 1, right = center;
         left >= 0 && right < length && text[left] == text[right];
         left--, right++) {
      palindromes++;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| all centers | O(n^2) | O(n) |

| measure | Big O |
|---|---|
| time | quadratic in the length |
| space | linear in the length |
