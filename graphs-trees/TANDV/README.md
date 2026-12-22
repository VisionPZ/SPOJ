# TANDV — Treasures and Vikings (SPOJ)

<https://www.spoj.com/problems/TANDV/>

## Problem

An `N` by `M` grid holds sea (`.`) and islands (`I`), plus start (`Y`), treasure (`T`), and a Viking ship (`V`).
Find if a fixed four-directional route from `Y` to `T` avoids sharing a clear row or column with `V` after every round.

Input starts with integers `N` and `M`.
The next `N` lines each contain `M` characters from `.`, `I`, `V`, `Y`, and `T`, with `V`, `Y`, and `T` each appearing once.

Output `YES` if a safe fixed route exists, or `NO` otherwise.

This table lists the constraints and judge limits.

| Item | Bound |
| --- | --- |
| Grid dimensions `N, M` | `1 <= N, M <= 700` |
| Total cells `N * M` | At most `490000` |
| Judge time limit | `1000` ms |
| Source size limit | `50000` bytes |
| Memory limit | `1536` MB |

The `490000` cell count drives the design toward a linear-time grid algorithm with flat arrays.

Sample input:

```
5 7
Y.....V
..I....
..IIIII
.......
...T...
```

Sample output:

```
YES
```

## Idea

Each cell has a closing time set by the Viking ship, like a hall shutter dropping once a guard sees it.
Run a breadth-first search (BFS) from `V` into `distBuf`, then propagate each row and column segment minimum into `dangerTime`.
A second BFS from `Y` keeps moves with `nextDist < dangerTime[nxt]`, beating `O((NM)^2)` pair search in linear time.

## Why It Works

1. After round `t`, an adversarial Viking can occupy any sea cell with `distBuf[u] <= t` by taking a shortest path and waiting.
2. Cell `x` is unsafe at round `t` if some `u` with `distBuf[u] <= t` shares its clear row or column segment.
3. Taking the minimum `distBuf` over every maximal horizontal and vertical sea segment assigns each cell `x` its exact first danger round `dangerTime[x]`.
4. Round checks run after your move, so starting at `Y` with `dangerTime[Y] == 0` stays legal if step one is safe.
5. Arriving at a cell earlier never hurts, because the Viking's reachable set only grows with time.
6. The second BFS visits every cell at its earliest safe arrival time and accepts `nxt` only when `nextDist < dangerTime[nxt]`.

This table defines the key terms used in the solver.

| Term | Meaning |
| --- | --- |
| `stride` | Padded row width `cols + 2` with an island border around the grid |
| `distBuf` | Reused array holding Viking distances first, then player distances |
| `dangerTime` | Earliest round at which `V` can see a cell along a row or column |
| `nextDist` | Player arrival round at a neighbor cell `nxt` |

Every rule of the two-player chase reduces to the single inequality `nextDist < dangerTime[nxt]`.

A script-traced worked example for the sample grid:

```
dangerTime grid (I = island):
 0  0  0  0  0  0  0
 6  5  I  1  1  1  0
 6  5  I  I  I  I  I
 6  5  8  8  8  8  8
 6  5  9  9  9  9  9

Safe route step (r,c) t < dangerTime:
t=0 (0,0) start
t=1 (1,0) 1 < 6
t=2 (2,0) 2 < 6
t=3 (3,0) 3 < 6
t=4 (3,1) 4 < 5
t=5 (3,2) 5 < 8
t=6 (4,2) 6 < 9
t=7 (4,3) 7 < 9
answer: YES
```

`Y` starts in sight of `V` (`dangerTime == 0`), yet stepping down at `t=1` escapes and reaches `T` at `t=7 < 9`.

## Code

**Viking distance BFS.** Computes the shortest step count from `V` to every reachable sea cell.

```cpp
static void runVikingBfs(int startCell, int stride) {
    int deltas[4];
    deltas[0] = -stride;
    deltas[1] = stride;
    deltas[2] = -1;
    deltas[3] = 1;

    int head = 0;
    int tail = 0;
    distBuf[startCell] = 0;
    queueBuf[tail++] = startCell;

    while (head < tail) {
        int curr = queueBuf[head++];
        int nextDist = distBuf[curr] + 1;
        for (int d = 0; d < 4; ++d) {
            int nxt = curr + deltas[d];
            if (grid[nxt] != 'I' && distBuf[nxt] == INF) {
                distBuf[nxt] = nextDist;
                queueBuf[tail++] = nxt;
            }
        }
    }
}
```

The loop visits each sea cell at most once using a flat array queue.
The surrounding `'I'` border eliminates all row and column bounds checks inside the inner loop.
Total work is proportional to the number of grid cells.

**Segment minimum propagation.** Computes `dangerTime` across every maximal horizontal and vertical sea segment.

```cpp
    for (int r = 1; r <= rows; ++r) {
        int rowBase = r * stride;
        int c = 1;
        while (c <= cols) {
            if (grid[rowBase + c] == 'I') {
                ++c;
                continue;
            }
            int segStart = c;
            int minDist = INF;
            while (c <= cols && grid[rowBase + c] != 'I') {
                int d = distBuf[rowBase + c];
                if (d < minDist) {
                    minDist = d;
                }
                ++c;
            }
            for (int k = segStart; k < c; ++k) {
                if (minDist < dangerTime[rowBase + k]) {
                    dangerTime[rowBase + k] = minDist;
                }
            }
        }
    }
```

Each segment scans forward to find its minimum `distBuf`, then writes that minimum back across the same span.
Islands reset `minDist` to `INF`, preventing sight lines from leaking across walls.
The vertical pass mirrors this exact loop over columns, keeping total cost linear in `rows * cols`.

**Safe player BFS.** Finds whether `Y` can reach `T` while strictly beating `dangerTime` on every move.

```cpp
    while (head < tail) {
        int curr = queueBuf[head++];
        int nextDist = distBuf[curr] + 1;
        for (int d = 0; d < 4; ++d) {
            int nxt = curr + deltas[d];
            if (grid[nxt] != 'I' && distBuf[nxt] == -1 && nextDist < dangerTime[nxt]) {
                if (nxt == treasureCell) {
                    return 1;
                }
                distBuf[nxt] = nextDist;
                queueBuf[tail++] = nxt;
            }
        }
    }
```

The strict check `nextDist < dangerTime[nxt]` rejects ties where `V` catches you on the same round you arrive at `nxt`.
Skipping `dangerTime` on `startCell` allows leaving `Y` even when `Y` begins in sight of `V`.
Each cell enters `queueBuf` at most once, keeping this pass linear in `rows * cols`.

## Complexity

This table breaks down runtime and memory by phase for `C = N * M`.

| Phase | Time | Space |
| --- | --- | --- |
| Input read | `O(C)` buffered bytes | `64` KiB buffer plus `grid` |
| Viking BFS | `O(C)` | `distBuf` and `queueBuf` |
| Danger propagation | `O(C)` | `dangerTime` |
| Player BFS | `O(C)` | Reuses `distBuf` and `queueBuf` |

Reusing `distBuf` and `queueBuf` avoids extra allocations and keeps memory near `6.5` MB at full scale.

This table summarizes the overall asymptotic bounds.

| Measure | Big O |
| --- | --- |
| Time | `O(N * M)` |
| Space | `O(N * M)` |

Tracking player-and-Viking position pairs would take `O((N * M)^2)` time and memory, while two linear passes scale cleanly to `700 x 700`.
