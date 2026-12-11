# GUESSTHE - Guess the Number (SPOJ)

<https://www.spoj.com/problems/GUESSTHE/>

## Problem

A hidden positive integer is described by a clue string: the i-th character is Y when the number is a multiple of i and N otherwise. For each string of at most 20 characters print the minimum number consistent with all clues, or -1. Input ends with a line containing `*`.

| item | bound |
|---|---|
| clue length | at most 20 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
YYNYY
YYYNNN
*
```

Output:

```
20
-1
```

## Idea

Any consistent number is a multiple of the lcm L of all positions marked Y, so the minimum candidate is L. It is a solution exactly when no position marked N divides L; otherwise the answer is -1.

## Why It Works

1. Multiples of every Y position are exactly the multiples of their lcm, so L is the smallest number satisfying all Y clues.
2. If some N position divides L, every multiple of L violates that clue, so no number works.
3. Otherwise L itself satisfies all clues and is minimal.

| term | meaning |
|---|---|
| `value` | lcm of the Y positions |
| `possible` | no N position divides it |

## Code

```cpp
    long long value = 1;
    for (int index = 0; index < length; index++) {
      if (clues[index] == 'Y') value = std::lcm(value, static_cast<long long>(index + 1));
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one string | O(L log L) | O(1) |

| measure | Big O |
|---|---|
| time | O(L log L) per string |
| space | O(1) |
