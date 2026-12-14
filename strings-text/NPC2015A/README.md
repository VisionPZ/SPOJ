# NPC2015A - Eefun's skill (SPOJ)

<https://www.spoj.com/problems/NPC2015A/>

## Problem

Given a string S and N questions, each question is a pair of letters X Y. Answer "YA" if some substring of S with at least two letters begins with X and ends with Y, otherwise answer "TIDAK".

| item | bound |
|---|---|
| S length | 1 to 1000000 |
| questions N | 1 to 1000000 |
| X, Y | 'A' to 'Z' |

Sample:

```
HALO
4
H O
L O
A O
O L
```

Output:

```
YA
YA
YA
TIDAK
```

## Idea

A substring that begins with X and ends with Y is a pair of positions `i < j` with `S[i] = X` and `S[j] = Y`. Such a pair exists exactly when the first occurrence of X is before the last occurrence of Y, so only those two positions per letter are needed.

## Why It Works

1. If a valid substring exists, its start `i` satisfies `first[X] <= i` and its end `j` satisfies `j <= last[Y]`, with `i < j`, hence `first[X] < last[Y]`.
2. Conversely, if `first[X] < last[Y]`, the substring from `first[X]` to `last[Y]` begins with X, ends with Y, and has at least two letters.
3. A letter that never appears keeps position `-1`, so the comparison fails and the answer is "TIDAK".
4. For `X = Y` the test becomes `first[X] < last[X]`, which holds exactly when X occurs at least twice.

| term | meaning |
|---|---|
| `first` | earliest index of each letter |
| `last` | latest index of each letter |

## Code

```cpp
  for (int index = 0; index < textLength; index++) {
    int letter = static_cast<unsigned char>(text[index]);
    if (first[letter] < 0) first[letter] = index;
    last[letter] = index;
  }
```

```cpp
    bool found = first[start] >= 0 && last[finish] >= 0 && first[start] < last[finish];
```

## Complexity

| phase | time | space |
|---|---|---|
| scan of S | O(\|S\|) | O(\|S\|) |
| one question | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(\|S\| + N) |
| space | O(\|S\|) |
