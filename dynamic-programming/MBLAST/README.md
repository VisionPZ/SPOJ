# MBLAST - BLAST (SPOJ)

<https://www.spoj.com/problems/MBLAST/>

## Problem

Two strings A and B over `a`-`z` and a blank cost K. An expansion inserts blanks anywhere; for two expansions of equal length the distance sums the per-position costs: `|ASCII difference|` for two letters, K for a letter against a blank. Minimize the distance.

| item | bound |
|---|---|
| length of A, B | up to 2000 |
| K | 1 to 100 |

Sample: `cmc`, `snmn`, K = 2 gives 10.

## Idea

An equal-length pair of expansions is an alignment: each column pairs two letters or one letter with one blank. That is edit distance with the substitution cost `|A[i] - B[j]|`, so

`dp[i][j] = min(dp[i-1][j-1] + |A[i]-B[j]|, dp[i-1][j] + K, dp[i][j-1] + K)`

with `dp[i][0] = i*K` and `dp[0][j] = j*K`. Only the previous row is kept, so memory is one row over the shorter dimension of the table.

## Why It Works

1. Every common-length expansion pair defines an alignment: columns with two letters are matches, columns with one blank are insertions.
2. A column with two blanks never helps: removing it keeps both expansions valid and leaves the distance unchanged.
3. Every alignment path is realizable as expansions by inserting a blank wherever a letter is skipped.
4. The recurrence enumerates the last column of an alignment, so the DP is a shortest path over all alignments; the base rows price blanking out a whole prefix and `dp[|A|][|B|]` is the optimum.

## Code

```cpp
static int trim(char *s) {
    int n = static_cast<int>(strlen(s));
    while (n > 0 && strchr(" \t\r\n", s[n - 1]) != nullptr) --n;
    s[n] = '\0';
```

```cpp
    for (int j = 0; j <= m; ++j) previous[static_cast<size_t>(j)] = j * k;
    for (int i = 1; i <= n; ++i) {
        current[0] = i * k;
        for (int j = 1; j <= m; ++j) {
            int diff = static_cast<unsigned char>(rows[i - 1]) -
                       static_cast<unsigned char>(cols[j - 1]);
            if (diff < 0) diff = -diff;
            int best = previous[static_cast<size_t>(j - 1)] + diff;
            best = std::min(best, previous[static_cast<size_t>(j)] + k);
            best = std::min(best, current[static_cast<size_t>(j - 1)] + k);
            current[static_cast<size_t>(j)] = best;
        }
        previous.swap(current);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(\|A\| * \|B\|) | O(min(\|A\|, \|B\|)) |
