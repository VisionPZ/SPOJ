# ADACLEAN - Ada and Clean (SPOJ)

<https://www.spoj.com/problems/ADACLEAN/>

## Problem

For each string of length N, count how many distinct substrings of length K it contains.

| item | bound |
|---|---|
| K | 1 to N |
| N per case | up to 100000 |
| sum of N over all cases | 3 * 10^5 |
| alphabet | 26 lowercase letters |

Sample:

```
5
3 2
aaa
5 1
abcba
4 2
abac
10 2
abbaaaabba
7 3
dogodog
```

Output:

```
1
3
3
4
4
```

## Idea

Build a suffix automaton of the string. Every state represents a range of substring lengths `(len(link), len(state)]`, each length appearing exactly once per state, so a state contributes one distinct substring of length K exactly when `len(link) < K <= len(state)`.

## Why It Works

1. In a suffix automaton every distinct substring corresponds to exactly one path from the root, and it ends in exactly one state.
2. A state with suffix link `link` represents exactly the lengths from `len(link) + 1` to `len(state)`.
3. Therefore a length-K substring is distinct and represented by that state iff `K` lies in that interval; summing over states counts each distinct length-K substring once.
4. The automaton has at most `2N - 1` states and is built in O(N) with clone transitions.

| term | meaning |
|---|---|
| `states[state].length` | longest substring represented by the state |
| `states[state].link` | suffix link to the state of its longest proper suffix |
| `stateCount` | number of automaton states for the current string |
| `activityLength` | K |

## Code

Extending the automaton for one character, including clone redirection:

```cpp
      int walker = lastState;
      while (walker != -1 && states[walker].next[character] == -1) {
        states[walker].next[character] = current;
        walker = states[walker].link;
      }
```

Counting the states whose length interval contains K:

```cpp
    for (int state = 1; state < stateCount; state++) {
      int shortest = states[states[state].link].length + 1;
      if (shortest <= activityLength && activityLength <= states[state].length) answer++;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| automaton build | O(N) | O(N) states |
| counting | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | O(sum of N) |
| space | O(max N) |
