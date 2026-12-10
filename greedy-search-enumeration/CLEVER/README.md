# CLEVER — The Clever Typist (SPOJ)

<https://www.spoj.com/problems/CLEVER/>

## Problem

A screen shows six digits with a cursor on one of them, starting at the leftmost position. Six keys act on it: Swap0 exchanges the cursor digit with position 1, Swap1 with position 6, Up and Down change the cursor digit by one (clamped at 9 and 0), and Left and Right move the cursor (clamped at the ends). For each query, given the starting digits and the password, print the minimum number of key presses that turns the screen into the password; the final cursor position is free.

Input is t, then t lines with two 6-digit strings. Output one integer per line.

| item | bound |
|---|---|
| queries t | about 1000 |
| state | 10^6 digit strings times 6 cursor positions |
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

Press keys until the screen matches the password: this is a shortest-path problem on the six million states `(digits, cursor)`. Search from both ends at once, like two search parties walking toward each other: one grows from the starting screen, the other from the six password states (one per cursor), and the answer is the first meeting depth.

Each side keeps its visited set in a shared array tagged with a per-query stamp, so no clearing is needed between queries. The smaller frontier is always the one expanded. A plain search from one side would have to wade through the whole middle of the graph.

## Why It Works

1. A state is the six digits plus the cursor, and each key press is one edge.
2. The password accepts any final cursor, so the target side starts from six states.
3. Every edge except the clamped no-ops is invertible: Up and Down are inverse, Left and Right are inverse, and the swaps are their own inverse. No-ops are self-loops and never help a shortest path.
4. Breadth-first layers give exact distances from each side.
5. When a newly reached state is already on the other side, `depth + 1 + other depth` is the shortest path through that state, and the first such meeting is optimal.
6. A stamp array makes each query O(1) to reset.

| term | meaning |
|---|---|
| `visitStamp` | per-query tag for each of the 6 000 000 states |
| `visitDistance` | depth reached from the nearest side |
| `stampForward`, `stampBackward` | the two tags of the current query |
| `forwardMove`, `backwardMove` | one key press, and its inverse |

A worked trace on `123456 654321`:

| presses | effect |
|---|---|
| 11 | the sample answer |
| 0 | already equal |
| 59 | `000000` to `999999`, the widest change |

## Code

**One press.** The operation switch decodes the cursor digit, applies the key and re-encodes the state. Swap operations are skipped when they change nothing.

```cpp
static inline int forwardMove(int state, int operation) {
  const int digits = state / cursorStates;
  const int cursor = state - digits * cursorStates;
  const int digit = (digits / powers[cursor]) % 10;
  switch (operation) {
    case 0: {
      if (cursor == 0) return -1;
      const int other = digits % 10;
      if (other == digit) return -1;
      return stateIndex(digits + (other - digit) * powers[cursor] + (digit - other), cursor);
    }
    case 1: {
      if (cursor == 5) return -1;
      const int other = (digits / powers[5]) % 10;
      if (other == digit) return -1;
      return stateIndex(digits + (other - digit) * powers[cursor] + (digit - other) * powers[5], cursor);
    }
```

`-1` marks a move that is a no-op or illegal, so the search never wastes a step on it.

**Two-sided search.** Each round expands the smaller frontier and checks for a meeting.

```cpp
  while (forwardCount > 0 && backwardCount > 0) {
    if (forwardCount <= backwardCount) {
      int nextCount = 0;
      for (int index = 0; index < forwardCount; index++) {
        const int state = frontierForward[index];
        const int base = visitDistance[state] + 1;
        for (int operation = 0; operation < 6; operation++) {
          const int target = forwardMove(state, operation);
          if (target < 0) continue;
          if (visitStamp[target] == stampBackward) return base + visitDistance[target];
          if (visitStamp[target] == stampForward) continue;
          visitStamp[target] = stampForward;
          visitDistance[target] = static_cast<int16_t>(base);
          nextForward[nextCount++] = target;
        }
      }
      memcpy(frontierForward, nextForward, sizeof(int) * nextCount);
      forwardCount = nextCount;
    } else {
```

The backward side uses `backwardMove`, the inverse key press, so its layers are exact distances to the password set.

## Complexity

| phase | time | space |
|---|---|---|
| one query | O(reached states) breadth-first | O(6 000 000) shared |
| all queries | O(t times reached states) | O(6 000 000) |

| measure | Big O |
|---|---|
| time | O(t · V) worst case, V = 6 000 000 |
| space | O(V) |

The meeting in the middle keeps typical searches to a small fraction of the graph, while a one-sided search would touch the whole reachable ball.
