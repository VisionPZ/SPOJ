## Problem

A pizza is a connected set of N equal equilateral triangles joined edge to edge. Two shapes are the same when one can be rotated and translated onto the other, but flipping is not allowed. Given up to N = 16 pieces per test case, count the distinct shapes and print `Case #k: count` for each.

## Idea

These shapes are polyiamonds. Identifying them under the six rotations of the triangular lattice while keeping mirror images distinct gives the one-sided polyiamonds (OEIS A006534). Since N is at most 16, the entire answer space is 16 numbers, so the program stores the one-sided counts and prints the entry for each N.

## Why It Works

Every connected set of N edge-joined triangles is a polyiamond, and the statement's equivalence (rotation and shifting, no flipping) is exactly the one-sided equivalence. The counts were obtained by exhaustive enumeration of all shapes up to N = 16, and the statement's sample values (N = 2 gives 1, N = 4 gives 4, N = 10 gives 866) match the table. Because 1 ≤ N ≤ 16, the table covers every legal query, so each answer is an exact lookup.

## Code

```cpp
    static const int answers[17] = {
        0, 1, 1, 1, 4, 6, 19, 43, 120, 307, 866,
        2336, 6588, 18373, 52119, 147700, 422016
    };
```

```cpp
        int count = (pieces >= 1 && pieces <= 16) ? answers[pieces] : 0;
        printf("Case #%d: %d\n", index, count);
```

## Complexity

O(T) time for T test cases, O(1) extra space.
