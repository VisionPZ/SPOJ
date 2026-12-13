# PLAYGAME - A game of coins (SPOJ)

<https://www.spoj.com/problems/PLAYGAME/>

## Problem

A stack of n coins allows a move that takes 1, 2 or 5 coins. Hemlata moves first and both play optimally; a player unable to move loses. Print "Hemlata" when the first player wins and "Ritu" otherwise, one line per test case. t is up to 100000 and n is up to 10^18.

Sample:

```
3
1
2
3
```

Output:

```
Hemlata
Hemlata
Ritu
```

## Idea

Multiples of 3 are losing positions for the player to move. Every legal move (1, 2 or 5) leaves a non-multiple of 3, and every non-multiple can move to a multiple: n % 3 == 1 takes 1, n % 3 == 2 takes 2. So Hemlata wins exactly when n % 3 != 0.

## Why It Works

1. With 0 coins the player to move loses, and 0 is a multiple of 3.
2. From a multiple of 3, subtracting 1, 2 or 5 gives a remainder of 2, 1 or 1 mod 3, never 0.
3. From a non-multiple, n % 3 == 1 removes 1 coin and n % 3 == 2 removes 2 coins, reaching a multiple of 3.
4. By induction on n, a position is losing exactly for the player to move when n is a multiple of 3, so Hemlata wins iff n % 3 != 0.

## Code

```cpp
    if (std::scanf("%llu", &coins) != 1) return 0;
```

```cpp
    std::puts(coins % 3 == 0 ? "Ritu" : "Hemlata");
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(1) | O(1) |
| whole input | O(t) | O(1) |
