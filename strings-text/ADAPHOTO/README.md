# ADAPHOTO - Ada and Photo (SPOJ)

<https://www.spoj.com/problems/ADAPHOTO/>

## Problem

Two terrain sketches are given, each a string over the four symbols `^` (hill), `v` (valley), `-` (plain) and `~` (lake). Print the length of the longest common contiguous substring of the two strings.

| item | bound |
|---|---|
| length of each string | 1 to 10^6 |
| symbols | `^`, `v`, `-`, `~` |
| time limit | 2 s |
| memory limit | 1536 MB |

Sample:

```
-~^v-
^--v
```

Output:

```
1
```

## Idea

Build a suffix automaton of the first string. Each state stands for a set of substrings sharing the same end positions, and `stateLength[state]` is the longest substring it represents. Then scan the second string through the automaton, keeping the current state and the length of the longest suffix of the scanned prefix that occurs in the first string, and record the maximum.

## Why It Works

1. The suffix automaton of the first string accepts exactly its substrings, so any match found while scanning is a common substring.
2. When a transition is missing, following suffix links lands on the longest suffix that may still be extendable, so no match is lost.
3. Every common substring is a suffix of some prefix of the second string, hence the running maximum equals the longest common substring.
4. Transitions are stored in a fixed four-slot table per state, so each step is O(1) and the whole scan is linear.

## Code

```cpp
  int position = lastState;
  while (position != -1 && transitions[position][value] == -1) {
    transitions[position][value] = current;
    position = suffixLink[position];
  }
```

```cpp
    while (state != 0 && transitions[state][value] == -1) {
      state = suffixLink[state];
      length = stateLength[state];
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| build automaton | O(|s1|) | O(|s1|) |
| scan second string | O(|s2|) | O(1) extra |
| total | O(|s1| + |s2|) | O(|s1|) |
