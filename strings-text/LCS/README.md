# LCS — Longest Common Substring (SPOJ)

<https://www.spoj.com/problems/LCS/>

## Problem

Given two strings of up to 250000 lowercase letters, print the length of their longest common substring.

| item | bound |
|---|---|
| length of each string | up to 250000 |
| alphabet | lowercase letters |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
alsdfkjfjkdsal
fdjskalajfkdsla
```

Output:

```
3
```

## Idea

Build a suffix automaton of the first string, then walk the second string through it. The automaton state after reading a prefix of the second string represents the longest suffix of that prefix which occurs in the first string; the answer is the maximum length reached.

## Why It Works

1. Every path from the initial state spells a substring of the first string, and every substring is a path.
2. The walk keeps a state and a length: on a missing transition it follows suffix links, shortening the match, until a transition exists or the initial state is reached.
3. The current length is therefore the longest common suffix of the processed prefix, so its maximum is the longest common substring.
4. The automaton has at most twice the length of the first string in states.

| term | meaning |
|---|---|
| `transitions[state][character]` | automaton edges |
| `link[state]` | suffix link |
| `longest[state]` | length of the state's longest string |
| `current` | length of the match ending here |

## Code

```cpp
    while (state != 0 && transitions[state][character] == 0) {
      state = link[state];
      current = longest[state];
    }
    if (transitions[state][character] != 0) {
      state = transitions[state][character];
      current++;
    } else {
      current = 0;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| build | O(n) | O(n times 26) |
| walk | O(m) | O(1) |

| measure | Big O |
|---|---|
| time | O(n + m) |
| space | O(n times 26) |
