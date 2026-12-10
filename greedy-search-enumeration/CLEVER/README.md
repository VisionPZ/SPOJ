# CLEVER — The Clever Typist (SPOJ)

<https://www.spoj.com/problems/CLEVER/>

## Problem

A screen shows six digits with a cursor on one of them, starting at the leftmost position. Six keys act on it: Swap0 exchanges the cursor digit with position 1, Swap1 with position 6, Up and Down change the cursor digit by one (clamped at 9 and 0), and Left and Right move the cursor (clamped at the ends). For each query, given the starting digits and the password, print the minimum number of key presses that turns the screen into the password; the final cursor position is free.

Input is t, then t lines with two 6-digit strings. Output one integer per line.

| item | bound |
|---|---|
| queries t | about 1000 |
| positions | 6 digits (0 to 9) |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1
123456 654321
```

Output:

```
11
```

## Idea

Notice that cursor movements and swaps (`Left`, `Right`, `Swap0`, `Swap1`) only permute the six original positions and determine which original positions the cursor has stood on, whereas `Up` and `Down` only adjust the numeric value of a digit while the cursor is standing on it. Because `Up` and `Down` never interact with swaps or cursor moves, any original digit that the cursor visits at least once can be adjusted directly from its starting value to its target value at the moment of that visit.

This decouples position permutation from digit adjustment. At startup we run a single breadth-first search over `(permutation, visitedMask, cursor)` using only the four movement and swap keys. Out of the `6! * 64 * 6 = 276,480` theoretical triples, only 5,605 are reachable, and after keeping the minimum cost per `(permutation, visitedMask)` and dropping masks dominated by a superset mask of no greater cost, only 943 patterns remain. Answering a query then scans those 943 patterns in microseconds.

## Why It Works

1. Each of the six initial slots `0..5` ends up at some final position `pos`, described by `perm[pos] = source`.
2. When the cursor moves to `cursor` or swaps a new slot into `cursor`, the slot currently at `cursor` becomes visited (`mask |= 1 << perm[cursor]`).
3. A slot `source` whose initial digit differs from its assigned target digit `goal[pos]` must be visited by the cursor at least once; if it is visited, changing its value takes `|start[source] - goal[pos]|` presses of `Up` or `Down`.
4. If a slot is never visited by the cursor (`(mask >> source) & 1 == 0`), its digit cannot change, so the pattern is valid only when `start[source] == goal[pos]`.
5. If two masks for the same permutation satisfy `(other & mask) == mask` and `cost(other) <= cost(mask)`, `other` is always at least as permissive and no more expensive, so `mask` can be pruned.

| term | meaning |
|---|---|
| `perm[pos]` | original index (`0..5`) that lands at final position `pos` |
| `mask` | 6-bit mask of original indices that the cursor stood on at least once |
| `visitedCost` | minimum swap + move steps to reach `(perm, mask, cursor)` |
| `patterns` | the 943 non-dominated `(perm, mask, cost)` triples |

A worked trace on key cases:

| query | presses | breakdown |
|---|---|---|
| `123456` to `654321` | 11 | swaps + moves + digit adjustments |
| `000000` to `900000` | 9 | 0 moves, 9 increments at position 0 |
| `000000` to `999999` | 59 | 5 right moves + 54 increments |

## Code

**Precomputing movement and swap patterns.** The breadth-first search explores the four positional operations (`Left`, `Right`, `Swap0`, `Swap1`) starting from the identity permutation with slot 0 visited and the cursor at 0.

```cpp
  while (head < tail) {
    const State current = bfsQueue[head++];
    for (int operation = 0; operation < 4; operation++) {
      State next = current;
      next.cost = current.cost + 1;
      if (operation == 0) {
        if (next.cursor == 0) continue;
        next.cursor--;
        next.mask |= 1 << next.perm[next.cursor];
      } else if (operation == 1) {
        if (next.cursor == 5) continue;
        next.cursor++;
        next.mask |= 1 << next.perm[next.cursor];
      } else if (operation == 2) {
        if (next.cursor == 0) continue;
        std::swap(next.perm[0], next.perm[next.cursor]);
        next.mask |= 1 << next.perm[next.cursor];
      } else {
        if (next.cursor == 5) continue;
        std::swap(next.perm[5], next.perm[next.cursor]);
        next.mask |= 1 << next.perm[next.cursor];
      }
      const int code = encodePermutation(next.perm);
      if (visitedCost[code][next.mask][next.cursor] >= 0) continue;
      visitedCost[code][next.mask][next.cursor] = next.cost;
      bfsQueue[tail++] = next;
    }
  }
```

Every transition marks the slot sitting under the cursor after the operation as visited.

**Evaluating a query across the 943 patterns.** Each pattern contributes its movement cost plus the absolute digit differences, rejecting unvisited slots whose digit must change.

```cpp
  int best = 1000000;
  for (int index = 0; index < patternCount; index++) {
    const Pattern &entry = patterns[index];
    int total = entry.cost;
    if (total >= best) continue;
    bool feasible = true;
    for (int position = 0; position < 6; position++) {
      const int source = entry.perm[position];
      const int difference = std::abs(startDigits[source] - goalDigits[position]);
      if (difference > 0 && ((entry.mask >> source) & 1) == 0) {
        feasible = false;
        break;
      }
      total += difference;
    }
    if (feasible && total < best) best = total;
  }
```

Because `patternCount` is 943, each query performs at most a few thousand integer operations.

## Complexity

| phase | time | space |
|---|---|---|
| startup pattern BFS | O(5 605) states | O(6! · 64 · 6) |
| one query | O(943 · 6) | O(1) |

| measure | Big O |
|---|---|
| time | O(P + t · M), P = 5 605, M = 943 |
| space | O(6! · 2^6 · 6) |

Precomputing the positional patterns once turns a six-million-state search per query into a 943-step loop.
