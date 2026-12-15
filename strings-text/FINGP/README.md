# FINGP - Fingerprints (SPOJ)

<https://www.spoj.com/problems/FINGP/>

## Problem

A pattern S and N fingerprints are given. A fingerprint belongs to the pattern when its last characters are exactly S. Print the number of matching fingerprints, then each match in lexicographical order, or `Wrong fingerprints!` when none match.

| item | bound |
|---|---|
| pattern length | 1 to 50 |
| fingerprints | 1 to 10 |
| fingerprint length | 1 to 50 |
| alphabet | letters, plus spaces in fingerprints |

Sample:

```
On
5
Pattern recognatiOn
CommOn patterN
game
organizatiOn
lion
```

Output:

```
2
Pattern recognatiOn
organizatiOn
```

## Idea

Read every line whole, because fingerprints may contain spaces. A fingerprint matches when it is at least as long as S and its final `|S|` characters equal S. Collect the matches, sort them, and print the count followed by the sorted lines.

## Why It Works

1. The definition asks for the last substring of the fingerprint to equal S, which is precisely a suffix comparison of length `|S|`.
2. Lines shorter than S are rejected first, so the suffix offset `size - |S|` is never negative.
3. `std::getline` keeps leading, trailing and inner spaces, so both matching and printing see the exact fingerprint.
4. Comparison is case sensitive and character by character, so uppercase letters sort before lowercase ones, matching the statement's alphabet order.
5. Sorting only the matches gives the required lexicographical output; when the list is empty the fixed failure line is printed instead.

| term | meaning |
|---|---|
| `pattern` | the special pattern S |
| `fingerprint` | one full input line, spaces included |
| `matches` | fingerprints whose suffix equals S |

## Code

Suffix test for one fingerprint:

```cpp
    if (fingerprint.size() >= pattern.size() &&
        fingerprint.compare(fingerprint.size() - pattern.size(), pattern.size(), pattern) == 0) {
      matches.push_back(fingerprint);
    }
```

Ordering and output:

```cpp
  std::sort(matches.begin(), matches.end());
  if (matches.empty()) {
    std::cout << "Wrong fingerprints!\n";
  } else {
    std::cout << matches.size() << "\n";
    for (const std::string& match : matches) std::cout << match << "\n";
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| read and test all fingerprints | O(N * L) | O(N * L) |
| sort matches | O(K log K) comparisons | O(K) |
| print | O(K * L) | O(1) extra |

| measure | Big O |
|---|---|
| time | O(N * L + K log K) |
| space | O(N * L) |

N is the fingerprint count, L the maximum string length (50), and K the number of matches (at most 10).
