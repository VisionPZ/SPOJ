## Problem

Awari with N boxes: box i holds P_i stones, and the only legal move picks a box i that contains exactly i stones, empties it, adds one stone to each box 1..i-1 and gives the last stone to the player. Moves continue while some box i contains exactly i stones. Decide whether the initial state can be played down to all boxes empty, printing S or N per test case, terminated by -1.

## Idea

Box i can only be changed by its own moves (remove i) and by moves of higher boxes (add 1), so once it holds more than i stones it can never move again and can never become empty. A winning play therefore keeps every box i at most i, and moves it exactly when it reaches i, before any higher box moves: the move counts are forced. Scanning i from N down to 1 with `higher = sum of m_j for j > i`, the number of moves of box i must be `m_i = (P_i + higher) / i`, exact and with `P_i <= i`. If every division is exact and no box starts overfull, the greedy "always move the smallest full box" play empties everything.

## Why It Works

Necessity: in any winning play box i never exceeds i (its content only grows from higher moves), so after `h` higher moves it has made exactly `floor((P_i + h)/i)` moves; at the end `h = sum_{j>i} m_j` and the remainder `(P_i + h) mod i` is the leftover stones, which must be 0, and `P_i <= i` must hold from the start.

Sufficiency: for any legal play, final content is non-negative, so `m_i <= (P_i + sum_{j>i} m_j) / i`. The smallest-full-first greedy is maximal: it never lets a box exceed i, it moves box i as soon as it reaches i, and induction from N down gives `M_i^greedy >= M_i` for every play, hence it performs the maximum number of moves. If all remainders are 0 the greedy ends at zero, which is exactly the maximum (each move removes one stone), so that play wins.

## Code

Reading one test case:

```cpp
    for (int index = 1; index <= boxCount; index++) {
      if (std::scanf("%lld", &stones[index]) != 1) return 0;
    }
```

The forced-move scan from the highest box down:

```cpp
    bool winnable = true;
    long long higherMoves = 0;
    for (int index = boxCount; index >= 1; index--) {
      if (stones[index] > index) winnable = false;
      long long total = stones[index] + higherMoves;
      if (total % index != 0) {
        winnable = false;
      } else {
        higherMoves += total / index;
      }
    }
```

## Complexity

O(N) time per test case and O(N) memory for the 501-element array, well within N <= 500.
