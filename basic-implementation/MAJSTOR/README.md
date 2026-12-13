## Problem

Rock-paper-scissors scoring against N friends over R rounds. In every round Sven's symbol is compared with each friend's symbol: 2 points for a win, 1 for a tie, 0 for a loss. Print the actual total score and the largest total he could have scored knowing every friend's symbol in advance.

| item | bound |
|---|---|
| rounds R | 1 to 50 |
| friends N | 1 to 50 |
| symbols | `S`, `P`, `R` |

Sample:

```
5
SSPPR
1
SSPPR
```

Output:

```
5
10
```

## Idea

Keep every friend's string. The actual score adds the points of Sven's symbol against each friend in each round. The best score treats rounds independently: try `R`, `P` and `S` in a round, add the points against all friends, and keep the largest.

## Why It Works

1. Points depend only on one pair of symbols in one round, so rounds never interact.
2. Summing those pairs reproduces the score of the game actually played.
3. A choice in one round cannot change another round, so the best total is the sum of the per-round best scores.
4. Trying all three symbols in every round covers every possible strategy.

## Code

```cpp
static int p(char a, char b) {
  if (a == b) return 1;
  if ((a == 'S' && b == 'P') || (a == 'P' && b == 'R') || (a == 'R' && b == 'S')) return 2;
  return 0;
}
```

```cpp
  for (int j = 0; j < r; j++) {
    for (int i = 0; i < n; i++) a += p(s[j], f[i][j]);
    int m = 0;
    for (int k = 0; k < 3; k++) {
      int t = 0;
      for (int i = 0; i < n; i++) t += p(c[k], f[i][j]);
      if (t > m) m = t;
    }
    b += m;
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| actual score | O(R * N) | O(R * N) for the stored strings |
| best score | O(3 * R * N) | O(1) extra |

| measure | Big O |
|---|---|
| time | O(R * N) |
| space | O(R * N) |
