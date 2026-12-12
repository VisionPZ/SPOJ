# SYNC13C - Ramesh and Suresh (SPOJ)

<https://www.spoj.com/problems/SYNC13C/>

## Problem

Two boxes hold c1 and c2 chocolates. A move empties one box and splits the other box into two non-empty boxes. Suresh moves first and the player who cannot move loses. Print the winner under optimal play.

| item | bound |
|---|---|
| cases T | 1 to 1000 |
| chocolates | 1 ≤ c1 ≤ c2 ≤ 10000 |

Sample input:

```
2
3 1
4 5
```

Output:

```
Ramesh
Suresh
```

## Idea

The position is losing exactly when both boxes hold an odd number of chocolates: every split of an odd total produces one even part, while an even box can always be split into two odd parts. Suresh starts, so Ramesh wins precisely on the odd-odd positions.

```cpp
    bool bothOdd = first % 2 != 0 && second % 2 != 0;
    std::printf("%s\n", bothOdd ? "Ramesh" : "Suresh");
```

## Why It Works

1. From `(odd, odd)` a move takes one odd box and splits the other odd box; since odd = even + odd, the result always contains an even box.
2. From any position with an even box, take the other box and split the even one into `1` and `even - 1`: both parts are odd, so the opponent gets `(odd, odd)`.
3. `(1, 1)` has no move and is odd-odd, so by induction on the total number of chocolates odd-odd positions lose and every position with an even box wins.
4. The second player Ramesh wins exactly when both boxes are odd; otherwise the first player Suresh wins.

| term | meaning |
|---|---|
| `first`, `second` | chocolates in the two boxes |

## Code

Every read is checked before it is used:

```cpp
    if (std::scanf("%d %d", &first, &second) != 2) return 0;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(T) |
| space | O(1) |
