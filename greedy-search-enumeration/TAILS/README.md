# TAILS - Tails all the way (SPOJ)

<https://www.spoj.com/problems/TAILS/>

## Problem

Twenty coins are given as 0 (tails) or 1 (heads). Flipping coin i also flips its immediate neighbours, and edge coins have only one neighbour. Find the minimum number of flips that turns every coin into 0.

| item | bound |
|---|---|
| coins | exactly 20 |
| values | 0 or 1 |
| solvability | guaranteed by the statement |

Sample:

```
0 0 1 1 1 0 0 1 1 0 1 1 0 0 0 0 0 0 0 0
```

Output:

```
3
```

## Idea

Coin i-1 is affected only by flips of i-1 and i. Once the decision for coin 0 is fixed, every later decision is forced: if coin i-1 is still 1, coin i must be flipped. So only two candidates exist, one per choice for coin 0, and the better solvable one is the answer.

## Why It Works

1. A flip of coin i toggles i-1, i and i+1, so after all flips up to i-1 are decided, only a flip of i can still change coin i-1.
2. Fixing whether coin 0 is flipped therefore determines the whole sequence by the rule "flip i exactly when coin i-1 is 1".
3. Running that rule for both choices of coin 0 covers every legal flip set, because any solution agrees with one of the two runs.
4. A run is valid only when the last coin ends at 0; the minimum flip count over valid runs is optimal.
5. Flipping a coin twice cancels, so an optimal solution flips each coin at most once and is one of these two runs.

| term | meaning |
|---|---|
| `state` | current coin values during one greedy run |
| `flips` | flips made in that run |
| `best` | minimum over valid runs |

## Code

Input, with the return value of every read checked:

```cpp
  for (int index = 0; index < coinCount; index++) {
    if (std::scanf("%d", &coins[index]) != 1) return 0;
  }
```

The forced flip, which also handles the right edge:

```cpp
      if (state[index - 1] == 1) {
        state[index - 1] ^= 1;
        state[index] ^= 1;
        if (index + 1 < coinCount) {
          state[index + 1] ^= 1;
        }
        flips++;
      }
```

Accepting a run only when the last coin is cleared, and keeping the minimum:

```cpp
    if (state[coinCount - 1] == 0 && (best < 0 || flips < best)) {
      best = flips;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| two greedy runs | O(20) | O(20) |

| measure | Big O |
|---|---|
| time | O(1), two passes over 20 coins |
| space | O(1), two 20-element arrays |
