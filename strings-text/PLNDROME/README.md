# PLNDROME - Palindrome (SPOJ)

<https://www.spoj.com/problems/PLNDROME/>

## Problem

A string of N lowercase letters receives M single-character updates. After each update, report whether the string is currently a palindrome. Each test case prints `Case k:` followed by one `YES`/`NO` line per query.

| item | bound |
|---|---|
| cases T | up to 15 |
| N | 1 to 100000 |
| M | 1 to 10000 |
| query | `i x`, 1-based position i, new character x |

Sample:

```
1
11
madamimadam
6
6 z
1 a
11 b
5 z
1 b
7 z
```

Output:

```
Case 1:
YES
NO
NO
NO
NO
YES
```

## Idea

A string is a palindrome exactly when every mirrored pair `(i, N-1-i)` with `i < N/2` holds equal characters. Keep one integer `mismatches`: the number of mirrored pairs that differ. An update touches one position, so only the pair containing that position can change; adjust the counter by comparing that pair before and after the write. The answer is `YES` iff `mismatches == 0`.

## Why It Works

1. Every position belongs to exactly one mirrored pair, and for odd N the middle position is its own partner.
2. The initial counter scans N/2 pairs, so it equals the number of unequal mirrored pairs.
3. Writing a character at position p can only alter the equality of the pair `(min(p, N-1-p), max(p, N-1-p))`; all other pairs keep both characters.
4. Removing the old pair's contribution and adding the new one keeps the counter exactly equal to the number of unequal pairs.
5. Zero unequal pairs is precisely the definition of a palindrome, and for a middle position the write changes nothing.

| term | meaning |
|---|---|
| `mismatches` | number of unequal mirrored pairs |
| `left`, `right` | the mirrored pair containing the updated index |

## Code

```cpp
    for (int left = 0; left < length / 2; left++) {
      if (text[left] != text[length - 1 - left]) mismatches++;
    }
```

```cpp
      int left = index < length - 1 - index ? index : length - 1 - index;
      int right = length - 1 - left;
      if (left != right) {
        if (text[left] != text[right]) mismatches--;
        text[index] = value;
        if (text[left] != text[right]) mismatches++;
      } else {
        text[index] = value;
      }
      std::printf("%s\n", mismatches == 0 ? "YES" : "NO");
```

## Complexity

| phase | time | space |
|---|---|---|
| initialization per case | O(N) | O(N) |
| each query | O(1) | O(1) |
| whole test case | O(N + M) | O(N) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(N) for the string |
