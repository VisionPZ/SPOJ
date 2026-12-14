# MSTRING

## Problem

Given two lowercase strings VOKI and TOKI with lengths at most 1000, print the length of the shortest subsequence of VOKI that is not a subsequence of TOKI. The statement says "substring" but defines it as one or more characters in order, not necessarily consecutive, so the objects are subsequences. The input guarantees that a solution exists, and there are exactly two strings, one per line.

## Idea

Process VOKI from right to left and keep `below[j]`, the length of the shortest subsequence of the processed suffix of VOKI that is not a subsequence of `TOKI[j:]`. For the current character `c = VOKI[i]` there are two choices: skip it, keeping `below[j]`, or start the subsequence with it. Let `q` be the first occurrence of `c` in TOKI at or after `j`. If `q` does not exist, `"c"` alone is uncommon and the candidate is 1. Otherwise `c + rest` is a subsequence of `TOKI[j:]` exactly when `rest` is a subsequence of `TOKI[q+1:]`, because `c` can only be matched at `q` or later, so the candidate is `1 + below[q+1]`. A next-occurrence table answers `q` in constant time, and the answer is `below[0]` after the whole of VOKI is processed.

## Why It Works

Every subsequence of `VOKI[i:]` either does not use `VOKI[i]`, which is covered by `below[j]`, or starts with it, which is covered by the second candidate, so the minimum is exact. For the second case, if `rest` is a subsequence of `TOKI[q+1:]` then `c + rest` is a subsequence of `TOKI[j:]` by matching `c` at `q`; conversely any match of `c + rest` in `TOKI[j:]` matches `c` at some position at least `q`, the first occurrence, so `rest` must fit in `TOKI[q+1:]`. The two cases are therefore equivalent and the recurrence is complete. Since `below` is only read for the suffix `i+1` and then overwritten by `current`, the rolling arrays hold exactly the needed state.

## Code

```cpp
  for (int character = 0; character < alphabet; character++)
    nextPosition[tokiLength][character] = tokiLength;
  for (int position = tokiLength - 1; position >= 0; position--) {
    for (int character = 0; character < alphabet; character++)
      nextPosition[position][character] = nextPosition[position + 1][character];
    nextPosition[position][toki[position] - 'a'] = position;
  }
```

```cpp
  for (int index = vokiLength - 1; index >= 0; index--) {
    const int character = voki[index] - 'a';
    for (int position = tokiLength; position >= 0; position--) {
      const int match = nextPosition[position][character];
      const int used = (match == tokiLength) ? 1 : 1 + below[match + 1];
      current[position] = std::min(below[position], used);
    }
    for (int position = 0; position <= tokiLength; position++) below[position] = current[position];
  }
```

## Complexity

With `n = |VOKI|` and `m = |TOKI|`, the next-occurrence table costs `O(26·m)`, the DP costs `O(n·m)`, and memory is `O(26·m)`, all bounded by roughly one million operations for the maximum length 1000.
