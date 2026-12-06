# DISUBSTR — Distinct Substrings (SPOJ)

<https://www.spoj.com/problems/DISUBSTR/>

## Problem

Given one string per case, count how many different substrings it contains. Two substrings count once even when they occur at several positions.

Input: the number of cases, then one string per case.

Output: one line per case with the number of distinct substrings.

| Quantity | Bound |
|---|---|
| String length | at most 1000 |
| Alphabet | uppercase Latin letters |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |

Sample input:

```text
2
ABABA
ABC
```

Sample output:

```text
9
6
```

## Idea

Build a suffix automaton. Every state represents a family of substrings that end at the same set of positions, and the state's length interval tells exactly how many new substrings it contributes.

A suffix automaton has one state per distinct end-position class. For a state with longest length `len` and suffix link to a state with length `linkLength`, the state represents substrings of every length from `linkLength + 1` through `len`. Summing `len - linkLength` over all non-initial states counts each distinct substring once.

Building the automaton takes one pass over the string. The naive way stores every substring in a hash set, which costs quadratic time and quadratic memory.

## Why It Works

1. Every substring of the text corresponds to a path from the initial state.
2. States group substrings that share the same set of ending positions.
3. The longest string of a state has length `len`.
4. The shortest string of a state has length `linkLength + 1`, because the suffix link points to the state of its longest proper suffix in another class.
5. The state therefore owns exactly `len - linkLength` distinct substrings.
6. The classes partition all distinct substrings, so the sum is the answer.

| Symbol | Meaning |
|---|---|
| `length[state]` | longest substring length in the state |
| `link[state]` | suffix link to the next class |
| `next[state][c]` | transition by character `c` |
| `stateCount` | number of automaton states |

For `ABABA`, the distinct substrings are `A`, `B`, `AB`, `BA`, `ABA`, `BAB`, `ABAB`, `BABA`, and `ABABA`, for a total of `9`. For `AAAA`, the four substrings are `A`, `AA`, `AAA`, and `AAAA`.

## Code

Extending the automaton adds one state and redirects suffix links when a split is needed.

```cpp
  void extend(int ch) {
    int current = stateCount++;
    length[current] = length[last] + 1;
    for (int c = 0; c < 26; ++c) next[current][c] = 0;
    int p = last;
    while (p != -1 && !next[p][ch]) {
      next[p][ch] = current;
      p = link[p];
    }
    if (p == -1) {
      link[current] = 0;
    } else {
      int q = next[p][ch];
      if (length[p] + 1 == length[q]) {
        link[current] = q;
      } else {
        int clone = stateCount++;
        length[clone] = length[p] + 1;
        for (int c = 0; c < 26; ++c) next[clone][c] = next[q][c];
        link[clone] = link[q];
        while (p != -1 && next[p][ch] == q) {
          next[p][ch] = clone;
          p = link[p];
        }
        link[q] = link[current] = clone;
      }
    }
    last = current;
  }
```

The answer is the sum of the length intervals of all non-initial states.

```cpp
  long long distinctCount() {
    long long total = 0;
    for (int i = 1; i < stateCount; ++i) {
      total += length[i] - length[link[i]];
    }
    return total;
  }
```

The driver resets the automaton for every case and feeds the characters.

```cpp
    automaton.init();
    for (int i = 0; inputBuffer[i] != '\0'; ++i) {
      automaton.extend(inputBuffer[i] - 'A');
    }
    printf("%lld\n", automaton.distinctCount());
```

## Complexity

Let `n` be the string length.

| Phase | Time | Space |
|---|---|---|
| Build the automaton | `O(n)` | `O(n)` |
| Sum the state intervals | `O(n)` | `O(1)` |
| One case | `O(n)` | `O(n)` |

Total time is `O(n)` per case and total space is `O(n)`. A hash set of all substrings costs `O(n^2)` time and memory.
