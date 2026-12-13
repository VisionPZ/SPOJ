# INS14C - Digo and Sharry (SPOJ)

<https://www.spoj.com/problems/INS14C/>

## Problem

A binary string of length N (N up to 1000) is reduced to K bits. Sharry moves first and deletes one bit per turn, trying to minimize the remaining string; Digo moves second, trying to maximize it. Print the final K-bit string.

| item | bound |
|---|---|
| cases T | up to 1000 |
| N | up to 1000 |
| K | 1 to N |

Sample:

```
2
5 3
10010
4 2
1111
```

Output:

```
010
11
```

## Idea

The number of deletions is `R = N - K`. Sharry makes `ceil(R/2)` of them, Digo makes `floor(R/2)`. Deleting the leftmost 1 is the smallest single deletion of a string, and deleting the leftmost 0 is the largest, so by backward induction each player's optimal move is exactly that: Sharry always removes the leftmost 1 while one exists, Digo the leftmost 0.

So with `a` Sharry moves and `b` Digo moves the outcome is fixed:

- if `a` exceeds the number of ones, Sharry deletes every 1 and the answer is K zeros;
- if `b` exceeds the number of zeros, Digo deletes every 0 and the answer is K ones;
- otherwise the answer is the string with the `a` leftmost 1s and the `b` leftmost 0s removed.

## Why It Works

1. For any binary string, deleting the leftmost 1 yields the lexicographically smallest result of all single deletions; deleting the leftmost 0 yields the largest.
2. The game value is monotone in the string: if `s <= t`, the same future deletion choices leave a smaller or equal result, so the minimax value of `s` is at most that of `t`.
3. Induction on the deletions left: Sharry's best move produces the smallest possible child string, and the monotone value makes it optimal; the mirror argument gives Digo's move.
4. Once both players follow the greedy rule, each removes their preferred bit from the left until it runs out, which is exactly the three-case description above.

| term | meaning |
|---|---|
| `removals` | N - K |
| `firstMoves` | deletions made by Sharry |
| `secondMoves` | deletions made by Digo |

## Code

```cpp
    if (firstMoves > ones) {
      for (int index = 0; index < keep; index++) result[index] = '0';
      result[keep] = '\0';
    } else if (secondMoves > zeros) {
      for (int index = 0; index < keep; index++) result[index] = '1';
      result[keep] = '\0';
    }
```

```cpp
      int oneQuota = firstMoves;
      int zeroQuota = secondMoves;
      int position = 0;
      for (int index = 0; index < length; index++) {
        if (text[index] == '1' && oneQuota > 0) {
          oneQuota--;
          continue;
        }
        if (text[index] == '0' && zeroQuota > 0) {
          zeroQuota--;
          continue;
        }
        result[position++] = text[index];
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(N) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(N) for the two string buffers |
