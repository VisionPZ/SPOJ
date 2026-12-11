# SAMER08D - DNA Sequences (SPOJ)

<https://www.spoj.com/problems/SAMER08D/>

## Problem

Given two lowercase strings and a threshold K, find the length of the longest common subsequence that can be split into consecutive segments, each segment being a contiguous run of length at least K present in both strings. Several test cases per file, each introduced by K and terminated by a line holding 0.

| item | bound |
|---|---|
| K | 1 to 100 |
| string length | 1 to 1000 |
| alphabet | 26 lowercase letters |
| test cases | several, ended by K = 0 |
| judge limit | 1 s, 1536 MB |

Sample:

```
3
lovxxelyxxxxx
xxxxxxxlovely
1
lovxxelyxxxxx
xxxxxxxlovely
3
lovxxxelxyxxxx
xxxlovelyxxxxxxx
4
lovxxxelyxxx
xxxxxxlovely
0
```

Output:

```
6
7
10
0
```

## Idea

A prefix DP over the two strings. `match[i][j]` is the length of the common suffix ending at the two current characters; `dp[i][j]` is the best answer for the two prefixes. A cell either skips a character from one string or closes a segment of at least K characters, and when the current run is longer than K it can also extend the run one character at a time.

## Why It Works

1. Any solution for the prefixes either ignores the last character of one string, which is `dp[i-1][j]` or `dp[i][j-1]`, or ends with a segment ending at the two current characters.
2. A segment of exactly K ending here is worth `dp[i-K][j-K] + K`.
3. A longer segment of length t is the same segment of length t-1 extended by one character, so `dp[i-1][j-1] + 1` covers every t > K by induction.
4. `match[i][j] >= K` guarantees the K characters before the cell are common, so each transition is legal.

| term | meaning |
|---|---|
| `match` | length of the common run ending at (i, j) |
| `dp` | best segmented common subsequence for the prefixes |
| `k` | minimum segment length |

## Code

```cpp
                if (first[i - 1] == second[j - 1]) {
                    match[index] = match[diagonal] + 1;
                } else {
                    match[index] = 0;
                }
```

```cpp
                if (match[index] >= k) {
                    best = std::max(best, dp[(i - k) * width + (j - k)] + k);
                    if (match[index] > k) {
                        best = std::max(best, dp[diagonal] + 1);
                    }
                }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(n * m) | O(n * m) |

| measure | Big O |
|---|---|
| time | O(n * m) per test case |
| space | O(n * m) |
