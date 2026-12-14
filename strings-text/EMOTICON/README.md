# EMOTICON - Emoticons (SPOJ)

<https://www.spoj.com/problems/EMOTICON/>

## Problem

N forbidden emoticons and M text lines per test case; change the fewest characters of the text into spaces so that no emoticon occurs inside a line. An emoticon occurs only as consecutive characters of one line. Input ends with `N = M = 0`, and each test case prints the minimum number of changes.

| item | bound |
|---|---|
| emoticons N | 1 to 100 |
| emoticon length | 1 to 15 |
| text lines M | 1 to 100 |
| line length | 0 to 80 |
| characters | letters, digits, `!?.,:;-_'#$%&/=*+(){}[]`, space |

Sample:

```
4 6
:-)
:-(
(-:
)-:
Hello uncle John! :-) :-D
...
```

Output:

```
11
8
```

## Idea

Build an Aho-Corasick automaton of the N emoticons and run a per-line DP over its states. At each character either keep it (advance in the automaton, allowed only into a non-terminal state) or turn it into a space (cost 1, state back to the root). The M lines are independent, so the per-line minima are summed.

## Why It Works

1. Every emoticon occurrence is a run of kept characters ending at a terminal automaton state, so forbidding terminal states forbids exactly the occurrences.
2. No emoticon contains whitespace, so a space can never be part of a match and the automaton state after a space is the root; the state therefore describes the suffix since the last changed character.
3. The DP keeps, for every reachable state, the minimum number of changes producing it, so the minimum over states after the last character is the optimum for the line.
4. Equivalently, occurrences are intervals and the answer is the minimum set of positions stabbing all intervals; the greedy that takes the earliest right endpoint is optimal. The oracle in `gen.py` uses that independent formulation.

## Code

Automaton construction with failure-link terminal propagation:

```cpp
  while (head < tail) {
    int node = queue[head++];
    terminal[node] = terminal[node] || terminal[failLink[node]];
    for (int symbol = 0; symbol < ALPHABET; ++symbol) {
      int child = goTo[node][symbol];
      if (child < 0) {
        goTo[node][symbol] = goTo[failLink[node]][symbol];
      } else {
        failLink[child] = goTo[failLink[node]][symbol];
        queue[tail++] = child;
      }
    }
  }
```

DP transition for one character:

```cpp
      int target = goTo[state][symbol];
      if (!terminal[target]) {
        if (nextCost[target] == INF) {
          nextCost[target] = current;
          nextActive[nextCount++] = target;
        } else if (current < nextCost[target]) {
          nextCost[target] = current;
        }
      }
      if (nextCost[0] == INF) {
        nextCost[0] = current + 1;
        nextActive[nextCount++] = 0;
      } else if (current + 1 < nextCost[0]) {
        nextCost[0] = current + 1;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| automaton build | O(total emoticon length + 256 × states) | O(256 × states) |
| one line | O(line length × states) | O(states) |

| measure | Big O |
|---|---|
| time | O(N × 15 + 256 × states + M × 80 × states) per test case |
| space | O(256 × states), states ≤ 1501 |
