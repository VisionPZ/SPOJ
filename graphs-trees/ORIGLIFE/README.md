# ORIGLIFE — Origin of Life (SPOJ)

<https://www.spoj.com/problems/ORIGLIFE/>

## Problem

A small grid evolves under a life-like rule. For each test case the input gives the grid size, a birth range and a survival threshold. The program decides whether the given pattern can be reached and reports how many predecessor steps are needed.

Input is the number of cases, then one line per case with `m n a b c`. Output is the distance, `0` when no predecessor exists, or `-1` when the chain is unreachable.

| Constraint | Value |
|---|---|
| Grid | at most 4 by 5 |
| Time limit | 5 s |
| Memory limit | 1536 MB |

Sample:

```text
1
1 1 1 1 1
```

## Idea

Treat each grid as one state. Enumerate every possible predecessor in the small state space, then run a breadth-first search backward from the states with no parent toward the target. The search visits each state once, so the first time it reaches the target gives the shortest chain.

## Why It Works

1. A grid of at most 20 cells has at most `2^20` states.
2. The rule maps every state to exactly one successor.
3. A state with no parent starts a chain.
4. Backward BFS explores chains in increasing length.
5. The first visit to the target is therefore the minimum distance.

| Term | Meaning |
|---|---|
| `stateCount` | `1 << cells` |
| `succ` | successor of each state |
| `hasparent` | whether some state maps to this one |
| `dist` | steps from a root |

## Code

Enumerating the predecessor relation:

```cpp
    vector<int> succ(stateCount);
    vector<char> hasparent(stateCount);
```

Backward breadth-first search:

```cpp
    vector<int> dist(stateCount, 1e9);
    vector<int> Q(stateCount);
```

Reporting the result:

```cpp
            printf("%d\n", dist[sb]);
            return;
```

## Complexity

Time is O(number of states) per case with a small constant. Space is O(number of states). A forward simulation from every possible start state would repeat the same work many times.
