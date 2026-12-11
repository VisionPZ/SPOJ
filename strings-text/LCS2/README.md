# LCS2 - Longest Common Substring II (SPOJ)

<https://www.spoj.com/problems/LCS2/>

## Problem

Given up to 10 strings of at most 100000 lowercase letters, print the length of their longest common substring.

| item | bound |
|---|---|
| strings | at most 10 |
| length each | at most 100000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
alsdfkjfjkdsal
fdjskalajfkdsla
aaaajfaaaa
```

Output:

```
2
```

## Idea

Build a suffix automaton of the first string. For every other string, walk the automaton to record the longest match ending at each state, propagate those matches down the suffix links, and keep the minimum over all strings per state. The answer is the maximum of those minima.

## Why It Works

1. Each state of the automaton represents substrings of one end set, and every substring is a path from the initial state.
2. The walk gives the longest suffix of the processed prefix that matches in the first string, per state.
3. A match at a state implies matches for all its suffix-link ancestors, capped by their own lengths, which the propagation encodes.
4. Taking the minimum over strings leaves, per state, the longest substring common to all, and the maximum over states is the answer.

| term | meaning |
|---|---|
| `transitions`, `link`, `longest` | automaton |
| `bestHere` | matches of the current string |
| `bestAll` | minimum over strings |

## Code

```cpp
    for (int index = total - 1; index >= 0; index--) {
      const int node = order[index];
      if (link[node] == -1) continue;
      const int candidate = std::min(bestHere[node], longest[link[node]]);
      if (candidate > bestHere[link[node]]) bestHere[link[node]] = candidate;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| build | O(n) | O(n times 26) |
| each other string | O(length) | O(states) |

| measure | Big O |
|---|---|
| time | O(total characters) |
| space | O(n times 26) |
