# QCJ3 - Coins Game (SPOJ)

<https://www.spoj.com/problems/QCJ3/>

## Problem

Coins lie on a line of squares numbered 0, 1, 2, ... and a move slides exactly one coin from square i to any square j < i. Players alternate, Tom moves first, and the player who makes the last move wins. For each test case, decide the winner.

Input: N on the first line, then for each case a line with S and a line with S integers; the i-th integer counts the coins on square i.

| item | bound |
|---|---|
| N, S, coins per square | less than 25 |

| judge limit | value |
|---|---|
| time | 1 s |
| memory | 1536 MB |
| source | 50000 B |

Sample:

```
2
1
1
1
2
```

Output:

```
Tom Wins
Hanks Wins
```

## Idea

Each coin on square i is a Nim heap of size i, because a move sends it to any smaller square, exactly like reducing a heap. The coins never interact, so the board is one Nim position and its Grundy value is the XOR of the squares holding an odd number of coins. Tom wins exactly when that XOR is non-zero.

## Why It Works

1. A move touches one coin and lowers its square, which is one legal Nim move on one heap.
2. Two coins on the same square cancel in the XOR, so only odd counts matter.
3. The Nim theorem says the XOR is zero exactly in losing positions, and here the last move wins the game.
4. Sample case 1 has XOR 1 and case 2 has XOR 1 ^ 1 = 0, matching "Tom Wins" and "Hanks Wins".

| term | meaning |
|---|---|
| `square` | 1-based square index, which is the heap size |
| `nimSum` | XOR of the squares with an odd coin count |

## Code

```cpp
    for (int square = 1; square <= size; square++) {
      int coins;
      if (std::scanf("%d", &coins) != 1) return 0;
      if (coins & 1) nimSum ^= square;
    }
```

Every coin count is read once; an even count toggles its square twice and vanishes.

```cpp
    std::printf("%s\n", nimSum == 0 ? "Hanks Wins" : "Tom Wins");
```

A zero XOR is a losing position for the player to move, so Tom loses it.

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(S) | O(1) |
| all cases | O(total squares) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1) |
