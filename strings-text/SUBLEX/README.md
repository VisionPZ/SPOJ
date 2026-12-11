# SUBLEX - Sublex (SPOJ)

<https://www.spoj.com/problems/SUBLEX/>

## Problem

Given a string of at most 90000 letters and up to 500 ranks K below 2^31, print the K-th smallest distinct substring in lexicographic order.

| item | bound |
|---|---|
| string length | up to 90000 |
| queries Q | up to 500 |
| K | below 2^31 |

## Idea

Build a suffix automaton of the string. Each state represents a set of substrings sharing an end set, and the paths from the initial state are exactly the distinct substrings. Count, per state, the number of non-empty strings reachable from it (`ways[v] = sum over edges v->u of (1 + ways[u])`), then walk from the initial state: for each edge in alphabetical order, its block holds the string itself plus `ways[u]` extensions, and the rank selects within blocks.

## Why It Works

1. Every distinct substring corresponds to exactly one path from the initial state of the automaton.
2. Lexicographic order of the substrings is the order of the paths read greedily by smallest edge.
3. The block of an edge `c` to `u` contains `c` followed by every string counted in `ways[u]`, so block sizes partition all strings.
4. Rank counts are computed from states with no outgoing edges backwards, which is a topological order by longest length.

| term | meaning |
|---|---|
| `ways[state]` | number of non-empty strings from the state |
| `rank` | remaining k |
| `transitions` | automaton edges |

## Code

```cpp
      for (int character = 0; character < 26 && !advanced; character++) {
        const int target = transitions[state][character];
        if (!target) continue;
        const long long block = 1 + ways[target];
        if (rank <= block) {
          std::printf("%c", 'a' + character);
          advanced = true;
          if (rank == 1) {
            rank = 0;
            break;
          }
          rank -= 1;
          state = target;
        } else {
          rank -= block;
        }
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| build | O(n) | O(n times 26) |
| one query | O(n) | O(1) |

| measure | Big O |
|---|---|
| time | O(n + Q n) |
| space | O(n times 26) |
