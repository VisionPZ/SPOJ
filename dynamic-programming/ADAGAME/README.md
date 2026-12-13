# ADAGAME - Ada and Game of Digits (SPOJ)

<https://www.spoj.com/problems/ADAGAME/>

## Problem

A four-digit number N (leading zeros allowed) and M turns. Ada and Vinit alternate, Ada first, and each turn increases one digit by one, with 9 wrapping to 0. After all turns Ada wins iff the final number is greater than N, otherwise Vinit wins. Both play optimally.

| item | bound |
|---|---|
| cases T | up to 200 |
| N | 0 to 9999 |
| turns M | 0 to 100 |

Sample:

```
5
0000 0
5566 3
3333 10
9999 9
1234 30
```

Output:

```
Vinit
Ada
Ada
Vinit
Ada
```

## Idea

Only the comparison of the final number with N matters, so score the game by the final number itself: Ada maximizes it and Vinit minimizes it. Ada wins exactly when the minimax value exceeds N. The value depends only on the current four-digit number, the turns left and whose turn it is, so build both value tables for every number 0..9999, iterating turns from 0 up to the largest M in the input, and answer each test case with one lookup.

## Why It Works

1. With zero turns left the value is the number itself, for either player.
2. On Ada's turn she picks the successor maximizing the Vinit-turn value; on Vinit's turn he picks the successor minimizing the Ada-turn value. This is backward induction over the exact game tree.
3. Ada wins against N iff her optimal strategy guarantees a final number above N, i.e. iff the Ada-turn value with M turns is greater than N.
4. A move is `(digit + 1) mod 10`: `+place` normally and `-9 * place` when the digit is 9.

## Code

```cpp
        int moved = number + (digit == 9 ? -9 : 1) * place;
```

```cpp
        if (vinitTurn[moved] > highest) highest = vinitTurn[moved];
        if (adaTurn[moved] < lowest) lowest = adaTurn[moved];
```

```cpp
    for (int index : waiting[step]) adaWins[index] = adaTurn[numbers[index]] > numbers[index];
```

## Complexity

| phase | time | space |
|---|---|---|
| precomputation | O(10000 * maxM) states, 4 moves each | O(10000) |
| one test case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(10000 * maxM + T) |
| space | O(10000 + T) |
