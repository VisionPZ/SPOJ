# GOC11A - String Expansion (SPOJ)

<https://www.spoj.com/problems/GOC11A/>

## Problem

Given a string S of lowercase letters and digits, build T by scanning S left to right: a letter is appended to T, and a digit N replaces T with N copies of T. The statement guarantees |T| <= 1000. Then Q queries follow, each an integer X; print the X-th character of T (1-indexed), or -1 when X is outside T.

| item | bound |
|---|---|
| test cases t | up to 10 |
| S | lowercase letters and digits |
| length of T | at most 1000 |
| Q | up to 100000 |
| X | integer query position |

Sample:

```
1
a3b2c1
2
4
5
```

Output:

```
b
a
```

## Idea

The expansion is a left-to-right fold: letters append one character, and a digit d maps T to d repetitions of T (d = 0 empties it, d = 1 leaves it unchanged). We only need the prefix of T up to the largest query that can be valid, so the expansion is truncated at a fixed cap of 10^6 characters, which is far above the guaranteed length 1000 and keeps memory bounded even when intermediate products explode before a later 0.

Every query is then answered by direct indexing into the stored prefix, printing -1 when X is not in [1, length].

## Why It Works

1. A digit d >= 2 produces T repeated d times, so character i of the new T equals character ((i-1) mod len(T)) + 1 of the old T: every position depends only on the prefix already built.
2. Truncating to a prefix of length `cap` preserves every prefix of length at most `cap`, because repetition copies a prefix and appending a letter only extends the end; a later 0 clears the string exactly as the full expansion would.
3. Since |T| <= 1000 and `cap` = 10^6, any query X <= |T| is answered from the capped prefix, and any X > |T| yields -1.
4. Queries are independent, so answering them in input order from the same prefix is exact.

## Code

```cpp
      const int times = current - '0';
      if (times == 0) {
        expanded.clear();
      } else if (times >= 2 && expanded.size() < cap) {
        const std::string base = expanded;
```

```cpp
      if (position >= 1 &&
          position <= static_cast<long long>(expanded.size())) {
        output.push_back(expanded[static_cast<std::size_t>(position - 1)]);
        output.push_back('\n');
```

## Complexity

| phase | time | space |
|---|---|---|
| expansion of S | O(L + C) | O(C) |
| Q queries | O(Q) | O(Q) |
| one test case | O(L + Q + C) | O(C + Q) |

| measure | Big O |
|---|---|
| time | linear in the input and the query count, with a constant expansion cap C = 10^6 |
| space | O(C + Q) |
