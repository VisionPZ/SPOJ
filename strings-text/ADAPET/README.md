# ADAPET - Ada and Pet (SPOJ)

<https://www.spoj.com/problems/ADAPET/>

## Problem

For each test case a non-empty lowercase string `s` and a count `K` are given. Find the minimum length of a string that contains `s` at least `K` times as a substring, where occurrences may overlap.

| item | bound |
|---|---|
| `K` | 1 to 1000000 |
| sum of string lengths | 500000 |
| answer | up to 5 * 10^11, needs 64 bits |

## Idea

Let `n = |s|` and `b` be the length of the longest proper border of `s` (a prefix that is also a suffix), which is the last value of the KMP failure function. Two consecutive occurrences of `s` can overlap in at most `b` characters, because any overlap is itself a border. Chaining copies with that overlap gives the answer

```
n + (K - 1) * (n - b)
```

## Why It Works

1. If two occurrences start `d` positions apart with `d < n`, they overlap in `n - d` characters, and that overlap is both a prefix and a suffix of `s`, so `n - d <= b`, i.e. `d >= n - b`.
2. Any `K` occurrences therefore span at least `n + (K - 1) * (n - b)` characters.
3. The bound is reached: `s` followed by repeated copies of `s[b..n-1]` has an occurrence starting every `n - b` positions, since the trailing `b` characters always match the leading `b`.
4. `K = 1` gives `n`, and the largest value `500000 + 999999 * 500000` fits comfortably in a signed 64-bit integer.

## Code

```cpp
    for (int index = 1; index < length; index++) {
      int border = failure[index - 1];
      while (border > 0 && text[index] != text[border]) {
        border = failure[border - 1];
      }
```

```cpp
    long long answer = static_cast<long long>(length) +
                       static_cast<long long>(repeats - 1) *
                           (length - failure[length - 1]);
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(n) | O(n) buffers, O(1) working state |
| whole input | O(sum of lengths) | O(max length) |
