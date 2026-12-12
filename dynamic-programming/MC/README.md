# MC - Minimum Cost (SPOJ)

<https://www.spoj.com/problems/MC/>

## Problem

Input is a sequence of line pairs `S`, `T`, each string at most 1000 characters, ending when the first string of a pair starts with `#`. Deleting a character from `S` costs 15, from `T` costs 30. For every pair, output the minimum cost that makes the two strings equal.

Sample:

```
axb
yab
ab
cd
ko
p
abcd
acdb
#
```

Output:

```
45
90
60
45
```

## Idea

The strings left after the deletions are equal, so they form a common subsequence of `S` and `T`. If that subsequence has length `L`, the cost is `15*(|S|-L) + 30*(|T|-L)`, which decreases as `L` grows. The optimum therefore keeps a longest common subsequence, computed with the classic two-row DP.

## Why It Works

1. Any deletion plan leaves a common subsequence, and any common subsequence can be kept by deleting the rest.
2. `15*(|S|-L) + 30*(|T|-L)` is strictly decreasing in `L`, so the best plan uses `L = LCS(S, T)`.
3. The DP recurrence `d[i][j] = d[i-1][j-1]+1` on equal characters and `max(d[i-1][j], d[i][j-1])` otherwise gives the LCS length, and row `i` only reads row `i-1`, so two rows suffice.

## Code

```cpp
        if (symbol == second[j - 1]) {
          current[j] = previous[j - 1] + 1;
        } else {
          current[j] = std::max(previous[j], current[j - 1]);
        }
```

```cpp
    const int common = previous[secondLength];
    const long long cost =
        15LL * (firstLength - common) + 30LL * (secondLength - common);
```

```cpp
    if (!first.empty() && first.front() == '#') break;
```

## Complexity

| phase | time | space |
|---|---|---|
| one pair | O(|S| * |T|) | O(|T|) |
| whole input | sum over pairs | O(|T|) |
