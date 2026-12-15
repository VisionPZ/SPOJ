# ANAGR - Anagrams (SPOJ)

<https://www.spoj.com/problems/ANAGR/>

## Problem

Each test case gives two strings. Letters compare case-insensitively and everything that is not a letter (spaces, punctuation) is ignored. If the two letter multisets are equal, print `YES`. Otherwise print the lexicographically smallest palindrome of lowercase letters that can be appended to one of the two strings so that they become anagrams, or `NO LUCK` when no such palindrome exists.

| item | bound |
|---|---|
| cases T | up to 100 |
| length of each string | 1 to 100 |
| judged on | the 26 lowercase letter counts |

Sample:

```
4
Computer programmer
mature germ romp crop
Awaaay
away
internet
web
the terminator
I'm rotten hater
```

Output:

```
YES
aa
NO LUCK
YES
```

## Idea

Reduce both strings to `int counts[2][26]`. Equal multisets answer `YES`. Otherwise appending letters can only repair the string with the smaller multiset, so the difference `counts[1] - counts[0]` must be non-negative in one direction, or the other one must be; when neither is, the answer is `NO LUCK`. The appended palindrome must use exactly that difference multiset. Such a palindrome exists iff at most one letter count is odd. The smallest one takes `diff[i] / 2` copies of each letter, in alphabetical order, as its left half, puts the single odd letter in the middle, and mirrors the half.

## Why It Works

1. Appending only adds letters, so the other string's multiset must be a sub-multiset of the one being extended; this fixes the direction of the difference.
2. The palindrome's multiset equals `counts[longer] - counts[shorter]`, because the result must be an anagram of the other string.
3. A multiset can be arranged as a palindrome exactly when at most one count is odd: every other count splits into mirrored pairs, and the odd letter is the center.
4. A palindrome is determined by its left half and center. Sorting the half ascending places the smallest letters first, and the center is the only letter left with an odd count, so the result is lexicographically smallest among all palindromes with that multiset.

| term | meaning |
|---|---|
| `counts[side][i]` | occurrences of letter `i` in one string |
| `diff[i]` | letters the palindrome must contain |
| `half` | left half of the palindrome |

## Code

```cpp
    bool forward = true;
    bool backward = true;
    for (int i = 0; i < 26; i++) {
      const int d = counts[1][i] - counts[0][i];
      if (d < 0) forward = false;
      if (d > 0) backward = false;
    }
```

```cpp
    std::string palindrome = half;
    if (oddIndex >= 0) palindrome.push_back(static_cast<char>('a' + oddIndex));
    palindrome.append(half.rbegin(), half.rend());
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(length + 26) | O(26) |
| all cases | O(total input + 26T) | O(26) |

| measure | Big O |
|---|---|
| time | linear in the input size |
| space | O(1), 26 counters per string |
