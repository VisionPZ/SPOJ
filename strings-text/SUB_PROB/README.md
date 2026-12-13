# SUB_PROB - Substring Problem (SPOJ)

<https://www.spoj.com/problems/SUB_PROB/>

## Problem

Given a text M and N query strings, decide for each query whether it occurs as a substring of M.

| item | bound |
|---|---|
| M | up to 100000 alphanumeric characters |
| N | less than 1000 |
| each S | up to 2000 alphanumeric characters |

Sample:

```
abghABCDE
2
abAB
ab
```

Output:

```
N
Y
```

## Idea

Build a suffix automaton of M once, then run every query through it: a query is a substring exactly when all of its characters can be followed as transitions starting from the initial state.

## Why It Works

1. Every state of the suffix automaton groups positions with the same end set, and every path from the initial state spells a substring of M.
2. Conversely every substring of M labels some path from the initial state, so walking S succeeds if and only if S occurs in M.
3. A failed transition means no substring of M has S as a prefix, so the answer is immediately N.
4. Each character of M creates at most two states, so the whole text costs O(|M|) states and O(|M|) transitions.

## Code

```cpp
    for (int index = 0; index < textLength; index++) {
      last = automaton.Extend(last, static_cast<unsigned char>(text[index]));
    }
```

```cpp
    int state = 0;
    for (int index = 0; index < size; index++) {
      state = FindEdge(state, static_cast<unsigned char>(text[index]));
      if (state == -1) return false;
    }
    return true;
```

## Complexity

| phase | time | space |
|---|---|---|
| build automaton | O(|M|) | O(|M|) |
| one query | O(|S|) | O(1) |

| measure | Big O |
|---|---|
| time | O(|M| + sum of |S|) |
| space | O(|M|) |
