# FINDSR - Find String Roots (SPOJ)

<https://www.spoj.com/problems/FINDSR/>

## Problem

For each string of at most 10^5 digits and lowercase letters, print the greatest N such that the string is a root repeated N times. Input ends with `*`.

| item | bound |
|---|---|
| string length | up to 100000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
abcabcabcabc
abcdefgh012
aaaaaaaaaa
*
```

Output:

```
4
1
10
```

## Idea

Compute the KMP failure table. The smallest period is `p = n - failure[n-1]`; if p divides n the answer is `n/p`, otherwise 1.

## Why It Works

1. `failure[n-1]` is the longest proper border, so `p` is the smallest period.
2. A string is a repetition exactly when its smallest period divides its length.
3. Then the root is `S[0..p-1]` and the count is `n/p`; otherwise only N = 1 works.

| term | meaning |
|---|---|
| `failure` | longest proper border per prefix |
| `period` | n minus the final border |

## Code

```cpp
    failure[0] = 0;
    for (int index = 1; index < length; index++) {
      int border = failure[index - 1];
      while (border > 0 && text[index] != text[border]) border = failure[border - 1];
      if (text[index] == text[border]) border++;
      failure[index] = border;
    }
    const int period = length - failure[length - 1];
    std::printf("%d\n", length % period == 0 ? length / period : 1);
```

## Complexity

| phase | time | space |
|---|---|---|
| one string | O(n) | O(n) |

| measure | Big O |
|---|---|
| time | O(total characters) |
| space | O(n) |
