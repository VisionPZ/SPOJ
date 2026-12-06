# MTWALK — Mountain Walking (SPOJ)

<https://www.spoj.com/problems/MTWALK>

## Problem

An N-by-N grid gives the elevation of every cell. A walk starts at the top-left corner and finishes at the bottom-right corner, moving up, down, left or right one step at a time. The goal is to choose a path whose highest and lowest elevations differ by the smallest possible amount.

**Input:** the first line holds N (2 ≤ N ≤ 100). The next N lines each hold N integers, each between 0 and 110.

**Output:** a single integer — the smallest possible difference between the highest and lowest cell on any valid path.

| Constraint | Value |
|---|---|
| Grid size (N) | 2 .. 100 |
| Cell height | 0 .. 110 |
| Time limit | 1000 ms |
| Memory limit | 256 MB |

**Sample**

```
Input:
5
1 1 3 6 8
1 2 2 5 5
4 4 0 3 3
8 0 2 3 4
4 3 0 2 1

Output:
2
```

## Idea

Pick a target difference, then see whether a walk exists where every cell stays inside an elevation window of that width. Sliding the window from the lowest possible height to the highest checks every band the path could use. If a walk exists for a difference of D, it also exists for any larger D, so the smallest D that works can be found with binary search over 0..110.

The connectivity check runs a BFS inside each window. Because the grid is at most 100×100 and the height range is only 111 values, even a linear sweep of all possible windows (at most 111 per binary search step) stays fast.

## Why It Works

1. A path's highest and lowest elevations define a window `[low, high]` of width `diff = high - low`. Every cell on the path lies inside this window, and the start and end cells do too.
2. For a fixed `diff`, checking every possible `low` from 0 to 110 - diff covers every window of width `diff`. A BFS from (0,0) that only steps into cells whose height is within `[low, low + diff]` determines whether that particular window permits a walk.
3. Feasibility is monotonic: if a walk exists with difference `diff`, it exists with difference `diff + 1` (the window grows). Binary search on `diff` finds the smallest feasible value.

**Example on the sample grid with diff = 2 and low = 0:**

Cells marked with `·` are outside the window.

```
· · 3 · ·     · · 2 · ·     · · 0 · ·     · · 2 · ·
· 2 2 · ·     · ∎ ∎ · ·     · · 0 · ·     · ∎ ∎ 2 1
```

The path `(0,2) → (1,2) → (1,1) → (2,1) → (2,2) → (3,2) → (3,3) → (4,3) → (4,4)` stays inside heights 0..2. No walk exists for diff = 1, so the answer is 2.

## Code

```cpp
struct Cell {
    int row;
    int col;
};
```

Cell holds the row and column of a grid position for the BFS queue.

```cpp
int dr[4] = {-1, 1, 0, 0};
int dc[4] = {0, 0, -1, 1};
```

The four cardinal moves: up, down, left, right.

```cpp
int canReachWithDiff(int diff) {
    for (int low = 0; low + diff < heightRange; ++low) {
        int high = low + diff;
        if (height[0][0] < low || height[0][0] > high) continue;
        if (height[gridSize - 1][gridSize - 1] < low ||
            height[gridSize - 1][gridSize - 1] > high) continue;
        memset(visited, 0, sizeof(visited));
        queue<Cell> q;
        visited[0][0] = 1;
        q.push({0, 0});
        while (!q.empty()) {
            Cell cur = q.front();
            q.pop();
            if (cur.row == gridSize - 1 && cur.col == gridSize - 1) return 1;
            for (int d = 0; d < 4; ++d) {
                int nr = cur.row + dr[d];
                int nc = cur.col + dc[d];
                if (nr < 0 || nr >= gridSize || nc < 0 || nc >= gridSize) continue;
                if (visited[nr][nc]) continue;
                if (height[nr][nc] < low || height[nr][nc] > high) continue;
                visited[nr][nc] = 1;
                q.push({nr, nc});
            }
        }
    }
    return 0;
}
```

For a candidate difference, slide a window of that width from bottom to top. The start and end cells must fall inside the window, otherwise skip it. A BFS from (0,0) explores only cells whose height lies inside the window. The walk succeeds when the BFS reaches (N-1, N-1).

```cpp
int main() {
    scanf("%d", &gridSize);
    for (int r = 0; r < gridSize; ++r)
        for (int c = 0; c < gridSize; ++c)
            scanf("%d", &height[r][c]);
    int left = 0;
    int right = heightRange - 1;
    int answer = heightRange - 1;
    while (left <= right) {
        int mid = (left + right) / 2;
        if (canReachWithDiff(mid)) {
            answer = mid;
            right = mid - 1;
        } else {
            left = mid + 1;
        }
    }
    printf("%d\n", answer);
    return 0;
}
```

Read the grid, binary search over the difference. The smallest diff that returns 1 from the BFS check is the answer. The range is 0..110, so at most 7 iterations.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Binary search (at most 7 rounds) | O(log H) | O(1) |
| Each check: up to 111 windows × BFS over N² cells | O(H × N²) | O(N²) |
| **Total** | **O(H × N² × log H)** | **O(N²)** |

H = 111, N ≤ 100, so the total work is at most 7 × 111 × 10,000 ≈ 7.8 million steps. A brute-force enumeration of every path would be exponential, so the binary-search-on-difference approach is the only practical one.