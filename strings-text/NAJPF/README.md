# NAJPF — Pattern Find (SPOJ)

<https://www.spoj.com/problems/NAJPF/>

## Problem

For each pair of lowercase strings A (text) and B (pattern), length up to 10^6, print how many times B occurs in A and the 1-based starting positions, or `Not Found`. Separate cases with a blank line.

| item | bound |
|---|---|
| cases T | up to 50 |
| lengths | up to 10^6 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3
ababab ab
aaaaa bbb
aafafaasf aaf
```

Output:

```
3
1 3 5

Not Found

1
1
```

## Idea

Knuth-Morris-Pratt: build the border table of the pattern, then scan the text once, never moving the text pointer backwards. Every time the pattern is fully matched, record the start and fall back to the longest proper border to allow overlaps.

## Why It Works

1. The border table gives, for each prefix, the longest proper prefix that is also a suffix.
2. On a mismatch the matched prefix is shortened to its border, which is the longest possible shift that can still match.
3. On a full match, falling back to the border finds overlapping occurrences such as `aa` in `aaa`.
4. Each text character advances the scan once, so the total work is linear.

| term | meaning |
|---|---|
| `failure[i]` | longest proper border of `pattern[0..i]` |
| `matched` | characters of the pattern matched so far |
| `positions` | 1-based starts of occurrences |

## Code

```cpp
    int matched = 0;
    for (int index = 0; index < textLength; index++) {
      while (matched > 0 && text[index] != pattern[matched]) matched = failure[matched - 1];
      if (text[index] == pattern[matched]) matched++;
      if (matched == patternLength) {
        positions.push_back(index - patternLength + 2);
        matched = failure[matched - 1];
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| border table | O(|B|) | O(|B|) |
| scan | O(|A|) | O(|A|) for the positions |

| measure | Big O |
|---|---|
| time | O(|A| + |B|) per case |
| space | O(|A| + |B|) |
