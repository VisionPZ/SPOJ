# GCPC11F - Decryption (SPOJ)

<https://www.spoj.com/problems/GCPC11F/>

## Problem

Each diary entry is one line of upper case letters and spaces, encrypted with a fixed Caesar shift d. The most frequent ciphertext letter is assumed to stand for E. Print the smallest d and the decrypted line, or NOT POSSIBLE when several d fit.

| item | bound |
|---|---|
| cases c | 1 to 100 |
| line length | at most 1000 characters |
| alphabet | A-Z and spaces |
| d | 0 to 25 |

Sample:

```
4
RD TQIJW GWTYMJWX INFWD JSYWNJX ZXJ F XNRUQJ JSHWDUYNTS YJHMSNVZJ
THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG
XVIDRE TFCCVXZRKV GIFXIRDDZEX TFEKVJK UVTIPGKZFE
XVIDRE TFCCVXZRKV GIFXIRDDZEX TFEKVJK
```

Output:

```
5 MY OLDER BROTHERS DIARY ENTRIES USE A SIMPLE ENCRYPTION TECHNIQUE
10 JXU GKYSA RHEMD VEN ZKCFI ELUH JXU BQPO TEW
17 GERMAN COLLEGIATE PROGRAMMING CONTEST DECRYPTION
NOT POSSIBLE
```

## Idea

Count the 26 letters of the line and let L be the letter with the maximum count. Since every letter moved by the same d, L is E shifted by d, so `d = (L - E) mod 26`. If two or more letters share the maximum count, several d are equally valid and the line is `NOT POSSIBLE`. Spaces are copied unchanged, and decryption subtracts d from each letter modulo 26.

## Why It Works

1. A Caesar shift is a bijection on the alphabet, so it preserves the frequency order: the most frequent ciphertext letter is exactly the most frequent plaintext letter shifted by d.
2. The statement fixes the most frequent plaintext letter to E, hence `d = (L - E) mod 26` for the unique most frequent ciphertext letter L.
3. A tie at the maximum gives at least two candidate shifts, each consistent with the same rule, so no unique distance exists and the answer is NOT POSSIBLE.
4. Subtracting d modulo 26 from every letter inverts the shift, and spaces are never encrypted so they pass through untouched.

| term | meaning |
|---|---|
| `counts` | occurrences of each of the 26 letters |
| `best` | maximum occurrence count |
| `winner` | the single letter reaching `best` |
| `shift` | recovered distance d |

## Code

```cpp
    int best = 0;
    for (int letter = 0; letter < 26; letter++) {
      if (counts[letter] > best) best = counts[letter];
    }
```

```cpp
    if (winners != 1) {
      std::printf("NOT POSSIBLE\n");
      continue;
    }
    const int shift = (winner - ('E' - 'A') + 26) % 26;
    std::printf("%d ", shift);
```

```cpp
      if (symbol >= 'A' && symbol <= 'Z') {
        std::putchar('A' + (symbol - 'A' - shift + 26) % 26);
      } else {
        std::putchar(symbol);
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one line | O(n) | O(1) |
| all cases | O(total input) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | 26 counters |
