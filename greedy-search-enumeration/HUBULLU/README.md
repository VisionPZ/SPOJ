# HUBULLU — Hubulullu (SPOJ)

<https://www.spoj.com/problems/HUBULLU/>

## Problem

The players Airborne and Pagfloyd take turns removing a numbered wooden piece from a bottle — along with every remaining piece whose number divides it. Whoever takes the last piece wins. Both play optimally. Given `N` (the number of pieces, numbered 1 to N) and the identity of the starting player, determine who wins.

Input: one integer `t` for the number of test cases, followed by `t` lines each holding `N` (1 ≤ N ≤ 2000000000) and `S` (0 = Airborne starts, 1 = Pagfloyd starts).

Output: one line per case reading `Airborne wins.` or `Pagfloyd wins.`.

| item | bound |
|---|---|
| N | 1 to 2 000 000 000 |
| S | 0 or 1 |
| judge limit | 3000 ms, 1536 MB, 30000 B |
| judge language | Python 3 (any accepted language) |

Sample:

```
Input:
2
10 0
6 1

Output:
Airborne wins.
Pagfloyd wins.
```

## Idea

The first player always wins, no matter what N is. The reason is a strategy-copying argument: if the second player had a winning response to every opening move, the first player could steal that response by making a safe opening move first and then becoming the second player for the rest of the game.

Picking the number 1 on the first turn removes only the piece marked 1 (since 1 has no divisors other than itself). After that move the bottle holds pieces 2 through N with the opponent to move. The first player has simply swapped seats: the second player now faces a strictly smaller game. By induction the player whose turn it is always wins.

## Why It Works

1. The number 1 divides every integer, but its only divisor in the set {1} is itself — taking 1 removes exactly one piece.
2. After the first player takes 1, the remaining set is {2, 3, ..., N}, and it is the second player's turn.
3. If the second player had a winning strategy for a set of size N-1 when moving first, the first player would now be the second player on a strictly smaller set — a contradiction by induction on N.
4. Base case N = 1: the first player takes the only piece and wins immediately.

Therefore the starting player always wins. The program only needs the value of S: 0 prints `Airborne wins.`, 1 prints `Pagfloyd wins.`. The value of N is read but never examined.

| identifier | meaning |
|---|---|
| `pieceCount` | N, the number of pieces |
| `startPlayer` | S, 0 for Airborne, 1 for Pagfloyd |
| `tokenPos` | current read position in the buffer |

Worked trace for N = 10, S = 0 (Airborne starts):

| turn | player | move | pieces removed | remaining |
|---|---|---|---|---|
| 1 | Airborne | 1 | {1} | {2, 3, ..., 10} |
| 2.. | Pagfloyd | any | at least one | at most 8 |
| ... | Airborne | ... | ... | ... |
| last | Airborne | last piece | — | empty |

Airborne never lets the opponent end the game.

## Code

**Input reading and output assembly.** One bulk read, split into tokens, then one batch write with trailing newline.

```python
#!/usr/bin/env python3
import sys
tokens = sys.stdin.buffer.read().split()
testCount = int(tokens[0])
outLines = []
tokenPos = 1
for _ in range(testCount):
    pieceCount = int(tokens[tokenPos]); startPlayer = int(tokens[tokenPos + 1])
    tokenPos += 2
    if startPlayer == 0:
        outLines.append("Airborne wins.")
    else:
        outLines.append("Pagfloyd wins.")
sys.stdout.write("\n".join(outLines) + "\n")
```

No data structures beyond the output buffer — one conditional branch per test case.

## Complexity

| metric | cost |
|---|---|
| time | O(t) |
| space | O(t) output buffer |

Reading and writing scale linearly with the number of test cases. Every case takes one conditional branch and one string append — no per-N computation at all.