# TEAM2 - Fitting in the Team (SPOJ)

<https://www.spoj.com/problems/TEAM2/>

## Problem

Four square suitcases with side lengths are packed into one square box. Find the smallest box side that holds all four without overlap.

Input: lines of four integers, until end of file.

Output: `Case n: side` per line.

| item | bound |
|---|---|
| sides | 1 to 1000000000 |
| cases | until end of file |
| time limit | 1 s |
| memory limit | 1536 MB |

Sample:

```
2 2 2 2
2 2 2 1
```

Output:

```
Case 1: 4
Case 2: 4
```

## Idea

Sort the four sides. The two largest squares must lie side by side or stacked, and either way the box must be at least their sum. That sum is also enough: put the two largest side by side, and the two smaller ones fit in the strip left above them.

So the answer is simply the sum of the two largest sides, O(1) per case. Searching over placements would be far slower.

## Why It Works

1. Two axis-aligned squares of sides `c` and `d` fit in a box only if `c + d` is at most the box side, because their ranges must be disjoint on one axis.
2. That gives the lower bound `S >= c + d` for the largest two.
3. Place `c` and `d` side by side: they use height `d` and width `c + d`.
4. The two smaller squares have sides at most `c`, so they fit in the remaining strip of height `c` and width `c + d`.
5. Therefore `S = c + d` is both necessary and achievable.

| term | meaning |
|---|---|
| `sides` | the four side lengths |
| `sides[2]`, `sides[3]` | the two largest after sorting |

Example `1 2 3 4`: the answer is `3 + 4 = 7`; two squares of side 4 and 3 already need width 7.

## Code

Sorting puts the two largest sides at the end:

```cpp
    std::sort(sides, sides + 4);
```

The answer is their sum:

```cpp
    fastio::writeInt(sides[2] + sides[3]);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |
| all cases | O(cases) | O(1) |

Big O: time O(1) per case, space O(1).
