# CATM — The Cats and the Mouse (SPOJ)

<https://www.spoj.com/problems/CATM/>

## Problem

A mouse and two cats move one square at a time on an `n` by `m` board. The mouse moves first, then both cats move, and the cycle repeats. The mouse escapes by stepping off any edge square. The task is to decide, for each starting position, whether the mouse can reach an edge before either cat can catch it.

Input: one board size `n m`, one count `k`, then `k` lines with the mouse row and column followed by the two cats' rows and columns.

Output: one line per case, `YES` if the mouse can escape and `NO` otherwise.

| Quantity | Bound |
|---|---|
| Board rows and columns | `1 <= n, m <= 100` |
| Cases per board | `k <= 10` |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |

Sample input:

```text
5 3
3
2 2 1 1 3 3
2 3 1 3 5 2
3 2 1 2 4 3
```

Sample output:

```text
NO
YES
YES
```

## Idea

Measure the board like a race track: run a breadth-first search from the mouse and from each cat, then look for an edge square the mouse reaches strictly before both cats.

The mouse needs one extra move to jump off after reaching an edge square. A cat moves right after the mouse, so the mouse survives only when its distance to that edge square is smaller than both cat distances. The program runs three BFS passes per case and scans the border. The naive way tries every mouse path and every cat reply, which branches exponentially.

## Why It Works

1. BFS gives the fewest moves from a source to every square.
2. Let an edge square have mouse distance `d`. The mouse arrives there after `d` of its moves, and each cat has then made `d` moves too.
3. If a cat distance is `d` or less, that cat can stand on the square and catch the mouse. If both cat distances are greater than `d`, the mouse jumps off on its next move.
4. If the mouse follows a shortest path to such a square, no cat can intercept it earlier. An interception at step `t` on square `x` would imply `catDistance(x) <= t`. The triangle inequality then gives `catDistance(edge) <= mouseDistance(edge)`, contradicting the strict comparison.

| Symbol | Meaning |
|---|---|
| `mouseDistance` | BFS distance from the mouse |
| `firstCatDistance` | BFS distance from the first cat |
| `secondCatDistance` | BFS distance from the second cat |
| `d` | distance from the mouse to an edge square |

For the first sample case, the mouse starts in the middle of a `5` by `3` board, and the cats sit on opposite corners. Every border square is reached by a cat no later than by the mouse, so the answer is `NO`. In the second case, the mouse starts on the right edge and escapes immediately, so the answer is `YES`.

## Code

The BFS explores four neighbors and records the first distance it reaches each square.

```cpp
void computeDistances(int startRow, int startColumn, int distance[maxSide][maxSide]) {
    for (int row = 0; row < rows; ++row) {
        for (int column = 0; column < columns; ++column) {
            distance[row][column] = infinity;
        }
    }
    std::queue<int> pending;
    distance[startRow][startColumn] = 0;
    pending.push(startRow * columns + startColumn);
    while (!pending.empty()) {
        int cell = pending.front();
        pending.pop();
        int row = cell / columns;
        int column = cell % columns;
        int nextDistance = distance[row][column] + 1;
        for (int direction = 0; direction < 4; ++direction) {
            int nextRow = row + rowStep[direction];
            int nextColumn = column + columnStep[direction];
            if (nextRow < 0 || nextRow >= rows || nextColumn < 0 || nextColumn >= columns) {
                continue;
            }
            if (distance[nextRow][nextColumn] != infinity) {
                continue;
            }
            distance[nextRow][nextColumn] = nextDistance;
            pending.push(nextRow * columns + nextColumn);
        }
    }
}
```

The escape test checks only border squares and requires a strict win against both cats.

```cpp
bool mouseEscapes() {
    for (int row = 0; row < rows; ++row) {
        for (int column = 0; column < columns; ++column) {
            if (row != 0 && row != rows - 1 && column != 0 && column != columns - 1) {
                continue;
            }
            if (mouseDistance[row][column] < firstCatDistance[row][column] &&
                mouseDistance[row][column] < secondCatDistance[row][column]) {
                return true;
            }
        }
    }
    return false;
}
```

The input reader walks one block of bytes and parses integers without allocating strings.

```cpp
long long nextInteger() {
    int current = nextByte();
    while (current != -1 && (current < '0' || current > '9') && current != '-') {
        current = nextByte();
    }
    if (current == -1) {
        return 0;
    }
    int sign = 1;
    if (current == '-') {
        sign = -1;
        current = nextByte();
    }
    long long value = 0;
    while (current >= '0' && current <= '9') {
        value = value * 10 + (current - '0');
        current = nextByte();
    }
    return sign * value;
}
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| One BFS | `O(n * m)` | `O(n * m)` |
| Three BFS passes per case | `O(n * m)` | `O(n * m)` |
| Border scan per case | `O(n * m)` | `O(1)` |
| All `k` cases | `O(k * n * m)` | `O(n * m)` |

Total time is `O(k * n * m)` and total space is `O(n * m)`. A path-enumerating solver pays an exponential number of branches per case.
