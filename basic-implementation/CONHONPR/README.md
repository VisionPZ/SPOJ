# CONHONPR - Contest Hall Preparation (SPOJ)

<https://www.spoj.com/problems/CONHONPR/>

## Problem

A contest hall is an N by M grid (N, M up to 100) where each cell holds a university ID (1 to 100) or -1 for an empty seat. Teams are adjacent when their cells touch in any of the 8 directions. For every test case (T up to 100) count how many distinct universities have at least two of their teams adjacent. Print that count on one line per case.

Sample:

```
3
3 3
1 2 3
2 2 2
1 1 1
3 3
1 2 3
3 -1 1
2 -1 2
3 3
1 2 3
-1 1 5
1 2 4
```

Output:

```
2
0
1
```

## Idea

Keep one boolean per university ID. Scan every occupied cell and look at its 8 neighbours; whenever a neighbour carries the same ID, mark that university. The answer is the number of marked IDs.

## Why It Works

1. A university needs counting exactly when some pair of its teams is adjacent, and every adjacent pair is seen from both of its cells during the scan.
2. Marking is idempotent, so a university with many adjacent pairs is still counted once.
3. Empty cells are -1 and can never equal a positive ID, so they never mark anything.
4. The flag array is reset for each test case, so answers do not leak between cases.

| term | meaning |
|---|---|
| `flagged` | one boolean per university ID |
| `team` | university ID of the current cell |

## Code

```cpp
        for (int dr = -1; dr <= 1; dr++) {
          for (int dc = -1; dc <= 1; dc++) {
            if (dr == 0 && dc == 0) continue;
            int nr = row + dr;
            int nc = col + dc;
            if (nr < 0 || nr >= rows || nc < 0 || nc >= cols) continue;
            if (grid[nr][nc] == team) flagged[team] = true;
          }
        }
```

```cpp
    int answer = 0;
    for (int id = 0; id <= 100; id++) {
      if (flagged[id]) answer++;
    }
    std::printf("%d\n", answer);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N·M) | O(1) |
| all cases | O(sum of N·M) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the grid size |
| space | O(1): a 100x100 grid and 101 flags |
