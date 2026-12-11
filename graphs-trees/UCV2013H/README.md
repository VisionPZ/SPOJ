# UCV2013H - Sending Email? No, Oil Slicks (SPOJ)

<https://www.spoj.com/problems/UCV2013H/>

## Problem

A binary image of N rows and M columns (both up to 250) contains slicks: 1-pixels connected by a shared row or column. For each image print the number of slicks, then each distinct size in ascending order with how many slicks have that size. Input ends with `0 0`.

| item | bound |
|---|---|
| rows, columns | up to 250 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
10 10
1 1 1 1 1 1 1 1 1 1
1 1 1 1 0 0 0 0 0 0
1 1 1 0 0 0 0 1 1 1
1 1 0 0 1 0 0 1 1 1
1 0 1 0 0 1 1 0 0 0
0 0 0 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0 0 0
1 1 1 1 1 1 1 1 1 1
0 0 0 0 0 0 0 0 0 0
1 1 1 1 1 1 1 1 1 1
0 0
```

Output:

```
7
1 2
2 1
6 1
10 2
20 1
```

## Idea

Flood fill every unvisited 1 with an explicit stack, clearing cells as they are visited, and collect the component sizes. Sort the sizes and run-length compress them for the output.

## Why It Works

1. Flood fill from a 1 reaches exactly its slick through shared rows and columns.
2. Clearing visited cells prevents recounting.
3. Each slick is counted once, so the sorted sizes give the exact distribution.

| term | meaning |
|---|---|
| `grid` | binary image, mutated to zeros |
| `pending` | explicit flood-fill stack |
| `sizes` | one entry per slick |

## Code

```cpp
            if (grid[nextRow][nextColumn] != 1) continue;
            grid[nextRow][nextColumn] = 0;
            pending.push_back({nextRow, nextColumn});
```

## Complexity

| phase | time | space |
|---|---|---|
| one image | O(N M) | O(N M) |

| measure | Big O |
|---|---|
| time | O(N M) per image |
| space | O(N M) |
