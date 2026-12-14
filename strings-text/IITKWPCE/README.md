# IITKWPCE - Palindromic Substrings (SPOJ)

<https://www.spoj.com/problems/IITKWPCE/>

## Problem

Break each given string into the minimum number of contiguous palindromic pieces and print that count.

| item | bound |
|---|---|
| cases T | up to 100 |
| string length | up to 2000 |

Sample:

```
4
abacdc
ababa
ababbacababbad
abcd
```

Output:

```
2
1
5
4
```

## Idea

A palindromic tree (eertree) stores every distinct palindromic substring as one node, with the longest palindromic suffix of each prefix available as `last`. For each node the suffix link points to the longest proper palindromic suffix, and palindromic suffixes are grouped into series where consecutive lengths differ by the same amount `delta`.

With `best[k]` the answer for the prefix of length `k`, every palindromic suffix of the current prefix is a candidate last piece, so `best[i + 1] = min(best[i + 1 - pieceLength] + 1)`. Walking the series links visits one representative per series, and `seriesBest` folds the minimum of a whole series into one value:

```cpp
    best[i + 1] = i + 1;
    for (int node = last; length[node] > 0; node = seriesLink[node]) {
      seriesBest[node] =
          best[i + 1 - (length[seriesLink[node]] + delta[node])];
      if (delta[node] == delta[suffixLink[node]]) {
        seriesBest[node] =
            std::min(seriesBest[node], seriesBest[suffixLink[node]]);
      }
      best[i + 1] = std::min(best[i + 1], seriesBest[node] + 1);
    }
```

## Why It Works

1. Every substring that matters as a piece is a palindromic suffix of some prefix, and the eertree exposes exactly those as the suffix-link chain of `last`.
2. Inside one series the palindromes are nested suffixes differing by `delta`, so the minimum `best` over the series is the smallest member's `best` combined with the series value already carried by the suffix link.
3. A series is represented by its longest member, and the series link jumps to the next distinct `delta`, so only O(log n) series are visited per position, amortized.
4. `best[k]` is finalized left to right, and every partition ends in a palindromic piece, so taking the minimum over all palindromic suffixes gives the exact optimum.

| term | meaning |
|---|---|
| `last` | longest palindromic suffix of the current prefix |
| `delta[node]` | `length[node] - length[suffixLink[node]]` |
| `seriesLink[node]` | longest suffix-link ancestor with a different `delta` |

## Code

The eertree insertion creates one node per new distinct palindrome and fixes its series data:

```cpp
      delta[created] = length[created] - length[suffixLink[created]];
      seriesLink[created] =
          delta[created] == delta[suffixLink[created]]
              ? seriesLink[suffixLink[created]]
              : suffixLink[created];
      last = created;
```

Each test case resets the tree and answers it independently:

```cpp
int solve(int n) {
  length[0] = -1;
  suffixLink[0] = 0;
  length[1] = 0;
  suffixLink[1] = 0;
  std::memset(transition, 0, sizeof(transition));
  int nodes = 2;
  int last = 1;
  best[0] = 0;
```

## Complexity

- Time: O(n log n) amortized per string, O(sum of lengths log max length) for the whole input.
- Space: O(n) nodes per string plus a 26-wide transition table, reused across cases.
