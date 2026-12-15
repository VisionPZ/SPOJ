# STSTRING - Strings (SPOJ)

<https://www.spoj.com/problems/STSTRING/>

## Problem

Given two strings A and B over the capital letters A to J, with `length(A) <= length(B) <= 6`, count the strings C that satisfy the operator `C ĉ {A, B}`: C has a length between those of A and B, and at the boundary lengths it must be lexicographically greater than A (when `length(C) = length(A)`) and smaller than B (when `length(C) = length(B)`). Adjacent characters of C must differ by more than 1 in ASCII value, so equal or consecutive letters are forbidden. Input is a sequence of `A B` pairs until EOF; print one count per pair.

| item | bound |
|---|---|
| length of A and B | 1 to 6 |
| alphabet | A to J (10 letters) |
| pairs per file | until EOF |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
A J
AA BCD
ABC DEFG
```

Output:

```
8
129
1770
```

## Idea

For every length L in `[length(A), length(B)]` the operator imposes at most one lexicographic bound: none when L is strictly between, `C > A` at the lower boundary, `C < B` at the upper boundary, and both when A and B have the same length. Precompute `suffixWays[r][c]`, the number of valid suffixes of length r that may follow character c, then count strings below a bound with a single left-to-right scan. The answer of a pair is assembled from at most six such counts.

```cpp
  for (int length = 1; length <= MAX_LENGTH; length++) {
    for (int previous = 0; previous < ALPHABET; previous++) {
      long long result = 0;
      for (int digit = 0; digit < ALPHABET; digit++) {
        if (adjacent(previous, digit)) result += suffixWays[length - 1][digit];
      }
      suffixWays[length][previous] = result;
    }
  }
```

## Why It Works

1. Every candidate C has exactly one length in `[length(A), length(B)]`, and the operator's rules only depend on that length, so the lengths can be counted independently and added.
2. `suffixWays[0][c] = 1` and `suffixWays[r][c]` sums `suffixWays[r-1][d]` over the letters d with `|c-d| > 1`; by induction it counts exactly the valid suffixes of length r after c.
3. `countLess(bound)` scans the bound: at each position it adds every valid string whose first difference is a smaller letter, then follows the bound's own prefix, stopping once that prefix repeats a forbidden adjacency or leaves the alphabet.
4. Hence `#(C > A) = total(L) - countLess(A) - valid(A)` and `#(A < C < B) = countLess(B) - countLess(A) - valid(A)`, where `valid(A)` is 1 exactly when A itself is a legal C; the range form is used only when both lengths are equal and is clamped at zero, since it is non-positive whenever A >= B, where no C exists.

```cpp
  for (int position = 0; position < length; position++) {
    int limit = bound[position] - 'A';
    if (limit < 0) limit = 0;
    if (limit > ALPHABET) limit = ALPHABET;
    for (int digit = 0; digit < limit; digit++) {
      if (previous >= 0 && !adjacent(previous, digit)) continue;
      result += suffixWays[length - position - 1][digit];
    }
    int current = bound[position] - 'A';
    if (current < 0 || current >= ALPHABET) break;
    if (previous >= 0 && !adjacent(previous, current)) break;
    previous = current;
  }
```

| term | meaning |
|---|---|
| `suffixWays[r][c]` | valid suffixes of length r after letter c |
| `countLess(bound)` | valid strings of that length strictly below bound |
| `validString(s)` | whether s is itself a legal C |

## Code

```cpp
    for (int length = firstLength; length <= secondLength; length++) {
      bool lowerBound = length == firstLength;
      bool upperBound = length == secondLength;
      if (lowerBound && upperBound) {
        long long range = countLess(second, length) - countLess(first, length) -
                          (validString(first, length) ? 1 : 0);
        if (range > 0) answer += range;
      } else if (lowerBound) {
        answer += totalStrings(length) - countLess(first, length) -
                  (validString(first, length) ? 1 : 0);
      } else if (upperBound) {
        answer += countLess(second, length);
      } else {
        answer += totalStrings(length);
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute | O(6 * 10 * 10) | O(6 * 10) |
| one pair | O((length(B) - length(A) + 1) * 6 * 10) | O(1) |

| measure | Big O |
|---|---|
| time | O(600) precompute plus O(360) per pair |
| space | O(60) |
