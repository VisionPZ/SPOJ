# MCOINS — Coins Game (SPOJ)

<https://www.spoj.com/problems/MCOINS/>

## Problem

Two players alternate removing 1, K or L coins from a tower; the one who takes the last coin wins. For each of m tower sizes print A if the first player (Asen) wins, B otherwise. Input is `K L m` then the tower sizes.

| item | bound |
|---|---|
| K, L | 1 < K < L < 10 |
| towers m | 3 < m < 50 |
| N | up to 1000000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2 3 5
3 12 113 25714 88888
```

Output:

```
ABAAB
```

## Idea

Fill a win table for every tower size up to the maximum: a position is winning when some legal move leads to a losing position. Then map each tower size to A or B.

## Why It Works

1. Zero coins is losing (the player to move cannot move).
2. A position is winning exactly when a move reaches a losing one, which is the table recurrence.
3. The table is filled in increasing order, so every needed smaller value is ready.
4. Moves are only 1, K and L, so the recurrence checks at most three predecessors.

| term | meaning |
|---|---|
| `winning[n]` | first player wins with n coins |
| `smallMove`, `largeMove` | K and L |

## Code

```cpp
  std::vector<char> winning(maximum + 1, 0);
  for (int coins = 1; coins <= maximum; coins++) {
    bool win = !winning[coins - 1];
    if (!win && coins >= smallMove) win = !winning[coins - smallMove];
    if (!win && coins >= largeMove) win = !winning[coins - largeMove];
    winning[coins] = win;
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| table | O(max N) | O(max N) |
| answers | O(m) | O(m) |

| measure | Big O |
|---|---|
| time | O(max N + m) |
| space | O(max N) |
