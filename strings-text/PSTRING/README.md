# PSTRING — Remove The String (SPOJ)

<https://www.spoj.com/problems/PSTRING>

## Problem

Given two strings X and Y, find the smallest number of characters to delete from X so the remaining string does not contain Y as a contiguous substring.

Input contains several test cases (one blank line between them). Each test case is two lines: first X, then Y. X is at most 10000 characters long. Y is at most 1000 characters long. Both contain only lowercase letters a–z.

For each test case, output one integer, the minimum deletions needed.

| Constraint | Limit |
|---|---|
| X length | ≤ 10000 |
| Y length | ≤ 1000 |
| Time limit | 2 s |

```
sample:
X = abcd
Y = abc
output: 1

X = abcde
Y = xyz
output: 0

X = aaaaa
Y = aa
output: 4

X = abcabc
Y = abc
output: 2
```

## Idea

Remove characters from X like crossing names off a list, but stop as soon as the forbidden pattern starts to form. The trick is to build a KMP automaton (a fast pattern-matching machine) from Y, then decide for each character of X whether to keep it or delete it, while tracking how much of Y would match the kept characters so far.

The automaton has one state for each prefix of Y (0 = no match, 1 = matched first character, …, `lenY` = full match). Full match is forbidden; whenever keeping a character would reach that state, delete instead. The DP keeps the minimum deletions per prefix length and automaton state. This is an O(|X|·|Y|) DP against O(2^|X|) naive.

## Why It Works

1. The KMP automaton captures all partial matches in Y with one integer per state. Two different strings that produce the same automaton state need the same future care — no need to remember earlier characters.
2. Deleting all copies of Y from X is equivalent to choosing a subsequence that avoids Y. The automaton tell us which subsequences are safe after each character.
3. The DP reuses one row per prefix length and writes the next row in O(|Y|), for O(|X|·|Y|) total.

| Term | Meaning |
|---|---|
| prefix function pi[k] | Longest proper prefix of Y[0..k] that is also a suffix |
| trans[state][letter] | Next automaton state after reading this letter while in `state` |
| DP[state] after prefix i | Minimum deletions for X[0..i) that end in automaton `state` |

Worked example: X = `ababc`, Y = `abc`

```
Building automaton for 'abc':
  state 0: 'a' -> 1, else -> 0
  state 1: 'b' -> 2, 'a' -> 1, else -> 0
  state 2: 'c' -> 3 (full match, illegal), else -> 0

Processing:
  'a': state 0 -> keep -> state 1 (cost 0)
  'b': state 1 -> keep -> state 2 (cost 0)
  'a': state 2 -> keep would go to 3 -> delete (cost 1, stay state 2)
  'b': state 2 -> delete -> state 2 (cost 2); keep -> state 2? 'b' at state 2 -> fallback to 0
       trans[2]['b'] = 0, keep -> state 0 (cost 1), delete -> state 2 (cost 2), best: keep -> 0 (cost 1)
  'c': state 0 -> keep -> state 1 (cost 1), done
Answer: min over states 0..2 = 1 (cost to reach state 0 or 1 is 1)
```

1 deletion produces `abbc` or `aabc` — neither contains `abc`.

## Code

```cpp
bool readLine(char* buf, int bufSize) {
  int pos = 0;
  while (true) {
    int ch = getchar();
    if (ch == EOF) {
      buf[pos] = 0;
      return pos > 0;
    }
    if (ch == '\n') {
      buf[pos] = 0;
      return true;
    }
    if (pos < bufSize - 1) {
      buf[pos++] = ch;
    }
  }
}
```
Reads the whole input one character at a time without skipping blank lines. Returns true even for an empty line, false only at end of file with no buffered characters.

```cpp
void buildAutomaton(const char* pattern, int patternLen) {
  for (int idx = 0; idx < patternLen; ++idx) {
    if (idx == 0) {
      prefixFunc[idx] = 0;
      continue;
    }
    int matchLen = prefixFunc[idx - 1];
    while (matchLen > 0 && pattern[idx] != pattern[matchLen]) {
      matchLen = prefixFunc[matchLen - 1];
    }
    if (pattern[idx] == pattern[matchLen]) {
      ++matchLen;
    }
    prefixFunc[idx] = matchLen;
  }
  for (int state = 0; state < patternLen; ++state) {
    for (int letter = 0; letter < 26; ++letter) {
      char ch = 'a' + letter;
      if (ch == pattern[state]) {
        transition[state][letter] = state + 1;
      } else if (state == 0) {
        transition[state][letter] = 0;
      } else {
        int fallback = prefixFunc[state - 1];
        while (fallback > 0 && pattern[fallback] != ch) {
          fallback = prefixFunc[fallback - 1];
        }
        if (pattern[fallback] == ch) {
          ++fallback;
        }
        transition[state][letter] = fallback;
      }
    }
  }
}
```
Standard KMP prefix function, then extended to a full 26-letter transition matrix. Each state `s` maps `trans[s][c]` to the longest Y-prefix that is a suffix of `(matched so far) + c`.

```cpp
int solveOneCase(const char* text, int textLen, const char* pattern, int patternLen) {
  if (patternLen == 0) return 0;
  buildAutomaton(pattern, patternLen);
  for (int state = 0; state < patternLen; ++state) {
    currentDP[state] = INF;
  }
  currentDP[0] = 0;
  for (int idx = 0; idx < textLen; ++idx) {
    int letter = text[idx] - 'a';
    for (int state = 0; state < patternLen; ++state) {
      nextDP[state] = INF;
    }
    for (int state = 0; state < patternLen; ++state) {
      if (currentDP[state] >= INF) continue;
      int keepState = transition[state][letter];
      if (keepState < patternLen) {
        if (currentDP[state] < nextDP[keepState]) {
          nextDP[keepState] = currentDP[state];
        }
      }
      int deleteCost = currentDP[state] + 1;
      if (deleteCost < nextDP[state]) {
        nextDP[state] = deleteCost;
      }
    }
    for (int state = 0; state < patternLen; ++state) {
      currentDP[state] = nextDP[state];
    }
  }
  int answer = INF;
  for (int state = 0; state < patternLen; ++state) {
    if (currentDP[state] < answer) {
      answer = currentDP[state];
    }
  }
  return answer;
}
```
The DP loop: for each character, try both keeping (when safe) and deleting, then roll the arrays forward. State `patternLen` (full match) is never entered — the `if (keepState < patternLen)` guard blocks it.

## Complexity

| Phase | Cost |
|---|---|
| Build automaton | O(26·|Y|) |
| DP over X | O(|X|·|Y|) |
| Total | O(|X|·|Y|) time, O(|Y|) space |

A naive approach that enumerates all subsets of positions to delete would cost O(2^|X|). The automaton compresses the pattern-matching memory into just |Y|+1 states, and the DP finds the optimal deletion set in |X|·|Y| steps.