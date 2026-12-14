# DNPALIN - Double Near Palindromes (SPOJ)

<https://www.spoj.com/problems/DNPALIN/>

## Problem

A near palindrome is a word that becomes (or stays) a palindrome when exactly one letter is changed to a different letter. A double near palindrome is a concatenation of two near palindromes. Given words of capital letters until `*END*`, decide for each word whether it is a double near palindrome.

| item | bound |
|---|---|
| word length | 1 to 25 letters |
| word count | unbounded, terminated by `*END*` |
| time limit | 1.2 s |

Sample:

```
BATMAN
CONSTANTINOPLE
*END*
```

Output:

```
BATMAN is a double near palindrome.
CONSTANTINOPLE is not a double near palindrome.
```

## Idea

For a word of length L, compare mirrored positions `(i, L-1-i)` and count mismatched pairs.

- 1 mismatch: change one letter of that pair to match the other, so the word is near.
- 0 mismatches: the word is already a palindrome. An odd length can change its middle letter and stay a palindrome; an even length cannot change any single letter without breaking a pair.
- 2 or more mismatches: one change fixes at most one pair, so the word is not near.

A word is double near when some split `1 <= k < L` has both `w[0..k)` and `w[k..L)` near. L is at most 25, so every split is tried.

## Why It Works

1. A letter change at position i only affects the mirrored pair `(i, L-1-i)`, or the middle position when `i = L-1-i`.
2. With exactly one mismatched pair, changing either letter of the pair to the other letter makes it match, and every other pair was already equal.
3. With zero mismatches, changing the middle letter of an odd-length word keeps it a palindrome; for an even length every position has a distinct partner, so any change breaks the palindrome.
4. With two or more mismatched pairs, a single change repairs at most one of them, so no change can reach a palindrome.
5. The double near definition is existential over the split point, so checking every non-empty split is exact.
6. Words are read as whitespace-separated tokens and processing stops at the `*END*` sentinel.

| term | meaning |
|---|---|
| `mismatches` | number of mirrored pairs with different letters |
| `split` | length of the first near palindrome |

## Code

```cpp
  return length % 2 == 1 ? mismatches <= 1 : mismatches == 1;
```

```cpp
    for (int split = 1; split < length && !doubled; split++) {
      doubled = nearPalindrome(word, split) &&
                nearPalindrome(word + split, length - split);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one word | O(L^2) | O(1) |
| whole input | O(total letters * 25) | O(1) |

| measure | Big O |
|---|---|
| time | quadratic in word length, linear in the input |
| space | O(1) |
