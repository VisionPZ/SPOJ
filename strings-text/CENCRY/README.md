# CENCRY - Cipher (SPOJ)

<https://www.spoj.com/problems/CENCRY/>

## Problem

Two infinite strings are used: the vowels `aeiouaeiou...` and the consonants `bcdfghjklmnpqrstvwxyz...`. A text is encrypted left to right. For a character c with occurrence number k (the current character included), find the k-th occurrence of c in the infinite string that contains it, and replace c by the character at the same position in the other infinite string.

| item | bound |
|---|---|
| cases t | not bounded by the statement |
| string length | below 50000 |
| alphabet | small Latin letters |
| time limit | 1 s |
| source limit | 50000 B |

Sample:

```
2
baax
aaa
```

Output:

```
abho
bhn
```

## Idea

Keep one counter per letter. A vowel with index v inside `aeiou` and occurrence k sits at position `(k-1)*5+v`, so the output is `consonants[position % 21]`. A consonant with index q inside the 21 letters and occurrence k sits at `(k-1)*21+q`, so the output is `vowels[position % 5]`.

## Why It Works

1. Every vowel repeats with period 5, so the k-th occurrence of the vowel at index v is exactly `(k-1)*5+v`.
2. Every consonant repeats with period 21, so the k-th occurrence of the consonant at index q is exactly `(k-1)*21+q`.
3. The two infinite strings are aligned position by position, so the replacement is the other string at that same position, reduced modulo its period.
4. Counters are reset for every test case, and each character only depends on its own letter count.

## Code

```cpp
            int c = text[i] - 'a';
            int k = ++counts[c];
```

```cpp
            if (vowelAt[c] >= 0) {
                text[i] = consonants[((k - 1) * 5 + vowelAt[c]) % 21];
            } else {
                text[i] = vowels[((k - 1) * 21 + consonantAt[c]) % 5];
            }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(length) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the total input |
| space | O(1) |
