# RANJAN02 - Tower of Hanoi Revisited (SPOJ)

<https://www.spoj.com/problems/RANJAN02/>

## Problem

Move a tower of n disks (1 to 35) from peg A to peg C, where direct moves between A and C are forbidden: every move must be to or from the middle peg B. Print the minimum number of moves.

| item | bound |
|---|---|
| cases t | several |
| disks n | 1 to 35 |
| moves | always below 2^64 |

## Idea

`T(n) = 3 T(n-1) + 2`, with `T(0) = 0`, hence `T(n) = 3^n - 1`.

## Why It Works

1. The largest disk must go A to B and later B to C, since A to C directly is impossible.
2. Before the first of those moves the n-1 smaller disks must sit on C, after it on A, and before the second move on A again, then finally on C.
3. Each of those three transfers is a full tower move of the same restricted kind, so the recurrence is forced.
4. Solving the recurrence gives the closed form, and small n are verified by a breadth-first search over states.

| term | meaning |
|---|---|
| `disks` | n |
| `power` | 3^n |

## Code

```cpp
    unsigned long long power = 1;
    for (int index = 0; index < disks; index++) power *= 3;
    std::printf("%llu\n", power - 1);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n) | O(1) |

| measure | Big O |
|---|---|
| time | O(t n) |
| space | O(1) |
