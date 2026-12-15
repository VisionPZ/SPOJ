# TWICE - Twice (SPOJ)

<https://www.spoj.com/problems/TWICE/>

## Problem

Given a string S of L lowercase letters, output the length of the longest substring that appears at least twice in S (occurrences may overlap), or 0 when no substring repeats.

| item | bound |
|---|---|
| L | 1 to 200000 |
| alphabet | 'a' to 'z' |

Sample:

```
11
sabcabcfabc
```

Output:

```
3
```

## Idea

Build the suffix array of S and the LCP array of adjacent suffixes. A repeated substring is a common prefix of two suffixes, and every pair of suffixes sharing a prefix of length k has an adjacent pair in sorted order with LCP at least k. The answer is the maximum LCP.

## Why It Works

1. Every occurrence of a repeated substring T starts at some suffix position, and two distinct occurrences give two distinct suffixes sharing the prefix T.
2. In suffix-array order, all suffixes between two suffixes sharing T also share T, so some adjacent pair shares at least T.
3. Conversely, an adjacent pair with LCP k is a substring of length k occurring at both of its positions.
4. Hence the maximum adjacent LCP is exactly the longest repeated substring; a string with a single suffix has LCP 0 and answer 0.

| term | meaning |
|---|---|
| `sa` | suffix array, positions sorted by suffix |
| `rankCur` | inverse of `sa` |
| `common` | LCP carried between neighbouring suffixes |

## Code

```cpp
  for (int h = 1; h < n; h <<= 1) {
    int p = 0;
    for (int i = n - h; i < n; i++) second[p++] = i;
    for (int i = 0; i < n; i++) {
      if (sa[i] >= h) second[p++] = sa[i] - h;
    }
```

```cpp
    const int j = sa[position - 1];
    while (i + common < n && j + common < n &&
           text[i + common] == text[j + common]) {
      common++;
    }
    if (common > answer) answer = common;
```

## Complexity

| phase | time | space |
|---|---|---|
| suffix array by doubling | O(L log L) | O(L) |
| LCP scan | O(L) | O(L) |

| measure | Big O |
|---|---|
| time | O(L log L) |
| space | O(L) |
