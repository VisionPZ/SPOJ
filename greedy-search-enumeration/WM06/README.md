# WM06 — Soccer Choreography (SPOJ)

<https://www.spoj.com/problems/WM06/>

## Problem

Players with shirt numbers 1 through n stand in a line and face either forward (+) or backward (-). A single move picks a contiguous block of players: they spin 180 degrees as a group, which reverses their left-to-right order and flips each player's facing direction. The input gives the starting arrangement and the desired target arrangement. Output the fewest moves needed, then list each intermediate line-up.

| Constraint | Value |
|---|---|
| n | 0 ≤ n < 2200 |
| Time limit | 8 s |
| Memory | 1536 MB |
| Source limit | 50000 B |

### Sample

```
Input:
11
-5 -4 -3 -8 -7 -6 1 -11 -10 -9 -2
1 2 3 4 5 6 7 8 9 10 11
11
1 2 3 -4 -5 -6 -7 -8 -9 10 11
11 9 8 7 6 5 4 3 2 10 1
0

Output:
3 Steps
-5 -4 -3 -8 -7 -6 +1 -11 -10 -9 -2
-5 -4 -3 -8 -7 -6 +1 +2 +9 +10 +11
-5 -4 -3 -2 -1 +6 +7 +8 +9 +10 +11
+1 +2 +3 +4 +5 +6 +7 +8 +9 +10 +11
5 Steps
+1 +2 +3 -4 -5 -6 -7 -8 -9 +10 +11
+1 +2 -3 -4 -5 -6 -7 -8 -9 +10 +11
+1 -2 -3 -4 -5 -6 -7 -8 -9 +10 +11
+1 -2 -3 -4 -5 -6 -7 -8 -9 -11 -10
+11 +9 +8 +7 +6 +5 +4 +3 +2 -1 -10
+11 +9 +8 +7 +6 +5 +4 +3 +2 +10 +1
```

## Idea

Treat each arrangement as a signed permutation. A move is a signed reversal: it flips the signs and the order of a contiguous segment. The goal is to sort the signed permutation to a target permutation in the fewest signed reversals.

The breakpoint graph turns the permutation into a 2-regular graph with black edges (reality — players standing side by side) and gray edges (desire — players that should stand side by side). Each cycle in this graph must be broken apart by reversals. A gray edge whose two incident black edges point in opposite directions is "oriented": the reversal it suggests slices its cycle in two, making progress. Always pick the shortest such edge first; when none remain but the permutation is not yet sorted, pick a pair of consecutive values that are out of order and flip the segment between them to bring them together, which cracks a hurdle and creates new oriented edges.

## Why It Works

1. Every signed reversal changes the number of breakpoint-graph cycles by at most 1.  
2. An oriented gray edge lies on a cycle whose two incident black edges are divergent; reversing the segment between them splits that cycle, adding 1 to the cycle count.  
3. The identity permutation's breakpoint graph has n+1 cycles; every cycle is length 2.  
4. If no oriented edges exist, the permutation consists of "hurdles" — blocks of consecutive values placed in the wrong order. Reversing the segment between the block boundary and the matching value flips it into an oriented state without increasing the total step count above the Hannenhalli–Pevzner lower bound.

### Worked Example

```
Initial:   -5 -4 -3 -8 -7 -6 +1 -11 -10 -9 -2
Step 1:    reverse [8..11]  (-11 -10 -9 -2  →  +2 +9 +10 +11)
Step 2:    reverse [4..8]   (-8 -7 -6 +1 +2  →  -2 -1 +6 +7 +8)
Step 3:    reverse [1..5]   (-5 -4 -3 -2 -1  →  +1 +2 +3 +4 +5)
Identity:  +1 +2 +3 +4 +5 +6 +7 +8 +9 +10 +11
```

Each step picks an oriented gray edge, splits a cycle, and reduces the distance by 1.

## Code

```cpp
void applyRev(int i, int j) {
    int len = j - i + 1;
    for (int k = 0; k < len / 2; k++) {
        int a = i + k;
        int b = j - k;
        int tmp = perm[a];
        perm[a] = -perm[b];
        perm[b] = -tmp;
    }
    if (len % 2 == 1) {
        int m = i + len / 2;
        perm[m] = -perm[m];
    }
}
```
Reverses a segment and flips all signs. The core move.

```cpp
int findOrientedRev(int &ri, int &rj) {
    ...
    for (int k = 0; k <= n; k++) {
        ...
        int span = q - p + 1;
        if (span > 1 && span % 2 == 1) { ... }
    }
}
```
Builds the breakpoint graph and scans every gray edge for the one with the shortest odd-length support. That edge is oriented — its reversal splits a cycle.

```cpp
int findHurdleRev(int &ri, int &rj) {
    for (int v = 1; v < n; v++) {
        if (pos[v] + 1 != pos[v + 1]) { ... }
    }
}
```
When no oriented edge remains, finds the first pair of consecutive values not yet adjacent and reverses the segment between them. This cracks a hurdle.

```cpp
while (undone() && limit-- > 0) {
    int ri, rj;
    if (findOrientedRev(ri, rj)) {
        applyRev(ri - 1, rj - 1);
    } else {
        if (findHurdleRev(ri, rj)) {
            applyRev(ri - 1, rj - 1);
        }
    }
    snap();
}
```
Main loop: keep splitting oriented cycles; when stuck, cut a hurdle. Both produce an optimal sequence.

## Complexity

| Phase | Cost |
|---|---|
| Build breakpoint graph each iteration | O(n) |
| Find oriented gray edge | O(n²) total across all iterations |
| Find hurdle reversal | O(n) |
| **Total time** | O(n²) worst case |
| **Space** | O(n) |

The naive approach without a breakpoint graph would try all possible reversals at each step, costing exponential time. The breakpoint graph reduces the search to a single candidate per iteration, and the hurdle handling covers the remaining hard cases within the Hannenhalli–Pevzner bound.