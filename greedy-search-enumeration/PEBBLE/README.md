# PEBBLE - Pebble Solver (SPOJ)

<https://www.spoj.com/problems/PEBBLE/>

## Problem

A binary string is cleared to all zeros. One move flips a chosen bit and every bit after it. For each input string, find the minimum number of moves.

Input: one bit string per line, until end of file.

Output: `Game #x: y` per line.

| item | bound |
|---|---|
| string length | up to 1000 |
| time limit | 1 s |
| memory limit | 1536 MB |

Sample:

```
0101
10000
00
```

Output:

```
Game #1: 3
Game #2: 2
Game #3: 0
```

## Idea

Walk left to right and track whether an odd number of previous moves flipped the current bit. If the bit is effectively 1, a move at this position is forced, because nothing later can change it.

That is one pass per string, O(n). Trying every sequence of moves would be exponential.

## Why It Works

1. A move at position `i` changes bit `i` and only bits after it.
2. So the leftmost effective 1 can only be fixed by a move exactly there.
3. After that move the parity of flips for the rest toggles.
4. Repeating this makes every choice forced, so the greedy count is the unique minimum.
5. The count equals the number of positions where `bit XOR parity` is 1.

| term | meaning |
|---|---|
| `parity` | flips inherited from earlier moves |
| `operations` | moves made so far |

Example `10000`: the leading 1 forces a move, giving `01111`; the next 1 forces another, giving `00000`. Two moves.

## Code

The forced-move scan:

```cpp
    int operations = 0;
    int parity = 0;
    for (int index = 0; index < length; index++) {
      if (((token[index] - '0') ^ parity) == 1) {
        operations++;
        parity ^= 1;
      }
    }
```

Formatting one answer line:

```cpp
    fastio::writeText("Game #");
    fastio::writeInt(gameNumber++);
    fastio::writeText(": ");
```

## Complexity

| phase | time | space |
|---|---|---|
| one string | O(n) | O(n) for the token |
| all strings | O(total bits) | O(max n) |

Big O: time O(total bits), space O(max n).
