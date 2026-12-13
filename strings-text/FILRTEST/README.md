# FILRTEST - File Recover Test (SPOJ)

<https://www.spoj.com/problems/FILRTEST/>

## Problem

Each test case gives a text length K and a non-empty lowercase string S. Print the maximum number of occurrences of S in a text of length K, where occurrences may overlap. Input ends with `-1 *`.

| item | bound |
|---|---|
| K | 1 to 10^9 |
| \|S\| | 1 to 10^6 |
| test cases | until `-1 *` |

Sample:

```
14 abcab
1000 abcde
1000000000 z
1 zzzzz
-1 *
```

Output:

```
4
200
1000000000
0
```

## Idea

Two overlapping occurrences of S share a border of S, so consecutive starts are at least `p = |S| - b` apart, where `b` is the longest proper border of S. Repeating S yields a text of period p in which S starts at every multiple of p. The answer is `0` when `K < |S|`, otherwise `1 + (K - |S|) / p`.

## Why It Works

1. If two occurrences start `d < |S|` apart, the prefix of length `|S| - d` equals the suffix of length `|S| - d`, so `|S| - d` is a border and `d >= p`.
2. Every pair of consecutive starts is therefore at least p apart, so m occurrences require `(m - 1) * p <= K - |S|`.
3. The infinite repetition of S has period p and contains S at every multiple of p, so `m = 1 + (K - |S|) / p` is achievable whenever `K >= |S|`.
4. When `K < |S|` no occurrence fits and the answer is 0.

| term | meaning |
|---|---|
| `border[i]` | longest proper border of `S[0..i]` |
| `period` | `|S| - border[|S| - 1]` |
| `length` | K, the text length |

## Code

```cpp
    for (int index = 1; index < size; index++) {
      int fallback = border[index - 1];
      while (fallback > 0 && text[index] != text[fallback]) fallback = border[fallback - 1];
      if (text[index] == text[fallback]) fallback++;
      border[index] = fallback;
    }
```

```cpp
    long long answer = 0;
    if (length >= size) {
      int period = size - border[size - 1];
      answer = 1 + (length - size) / period;
    }
    std::printf("%lld\n", answer);
```

## Complexity

| phase | time | space |
|---|---|---|
| border table | O(\|S\|) | O(\|S\|) |
| answer | O(1) | O(1) |
| all cases | O(sum of \|S\|) | O(max \|S\|) |

| measure | Big O |
|---|---|
| time | O(sum of \|S\|) |
| space | O(max \|S\|) |
