# EPALIN - Extend to Palindrome (SPOJ)

<https://www.spoj.com/problems/EPALIN/>

## Problem

For each input line (length up to 100000, until EOF), print the shortest palindrome obtained by appending characters to the end.

| item | bound |
|---|---|
| length | up to 100000 |
| lines | several, until EOF |

Sample:

```
aaaa
abba
amanaplanacanal
xyz
```

Output:

```
aaaa
abba
amanaplanacanalpanama
xyzyx
```

## Idea

Find the longest palindromic suffix with KMP: build `reverse(s) + '#' + s`, and the failure value at the end is the length L of the longest suffix of s that is a palindrome. Then append `reverse(s[0..n-L-1])`.

## Why It Works

1. The failure at the end is the longest prefix of `reverse(s)` that is a suffix of s.
2. A suffix u of s that equals a prefix of `reverse(s)` satisfies `u = reverse(u)`, hence is a palindrome.
3. Keeping the longest palindromic suffix minimizes the appended part, and appending the reversed remainder makes the whole string a palindrome.
4. The KMP table is linear, so very long lines are handled.

| term | meaning |
|---|---|
| `combined` | `reverse(s) + '#' + s` |
| `palindromicSuffix` | L |
| output | `s` plus the reversed prefix of length n-L |

## Code

```cpp
    const int palindromicSuffix = failure[position - 1];
    std::printf("%s", text);
    for (int index = length - palindromicSuffix - 1; index >= 0; index--) {
      std::putchar(text[index]);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one line | O(n) | O(n) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(n) |
