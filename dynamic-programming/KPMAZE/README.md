# KPMAZE — Maze (SPOJ)

<https://www.spoj.com/problems/KPMAZE/>

## Problem

A rectangular maze has `W` columns and `H` rows of square plates. Some walls already separate neighboring plates. A maze is correct when every pair of plates has exactly one path between them. Walls may only be added, never removed. The task is to count how many different correct mazes can be built from the current one.

Input: `W H`, then `K`, then `K` lines with two pairs of plate coordinates describing existing walls.

Output: one integer, the number of ways to complete the maze.

| Quantity | Bound |
|---|---|
| Width and height | `1 <= W, H <= 5` |
| Existing walls | `K >= 0` |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |

Sample input:

```text
2 2
0
```

Sample output:

```text
4
```

## Idea

A correct maze is a spanning tree: connected and acyclic. Adding walls removes edges, so the answer is the number of spanning trees of the graph whose edges are the plate adjacencies that are still open.

Kirchhoff's matrix-tree theorem says that this count equals any cofactor of the graph's Laplacian matrix. Build the Laplacian by placing `+1` on each open edge's endpoints and `-1` in the two edge entries, delete the last row and column, and take the determinant.

The grid has at most `25` plates, so a `24` by `24` determinant is tiny. The program uses Bareiss elimination, which keeps every intermediate value an integer.

## Why It Works

1. Exactly one path between every pair is the definition of a tree.
2. Every plate must remain reachable, so the kept edges must connect all plates.
3. A cycle would give two paths between some pair, so the kept edges must be acyclic.
4. A connected acyclic graph on all plates is a spanning tree.
5. The matrix-tree theorem counts spanning trees as a Laplacian cofactor.
6. Bareiss elimination computes an integer determinant with exact division.

| Symbol | Meaning |
|---|---|
| `laplacian` | graph Laplacian of the open adjacencies |
| `reduced` | Laplacian with one row and column removed |
| `previousPivot` | divisor from the previous Bareiss step |

For a `2` by `2` grid with no walls, the four spanning trees are the four ways to remove one of the four edges. The answer is `4`.

## Code

The Laplacian is built only from adjacencies that the existing walls do not block.

```cpp
        for (int row = 0; row < height; ++row) {
            for (int column = 0; column < width; ++column) {
                int plate = row * width + column;
                if (column + 1 < width && !verticalWall[row][column]) {
                    connect(plate, plate + 1);
                }
                if (row + 1 < height && !horizontalWall[row][column]) {
                    connect(plate, plate + width);
                }
            }
        }
```

A wall is stored by its orientation so the edge is skipped in both directions.

```cpp
            if (firstRow == secondRow) {
                int row = static_cast<int>(firstRow) - 1;
                int leftColumn = static_cast<int>(firstColumn) - 1;
                int rightColumn = static_cast<int>(secondColumn) - 1;
                if (leftColumn > rightColumn) {
                    int temporary = leftColumn;
                    leftColumn = rightColumn;
                    rightColumn = temporary;
                }
                verticalWall[row][leftColumn] = true;
            } else {
                int column = static_cast<int>(firstColumn) - 1;
                int upperRow = static_cast<int>(firstRow) - 1;
                int lowerRow = static_cast<int>(secondRow) - 1;
                if (upperRow > lowerRow) {
                    int temporary = upperRow;
                    upperRow = lowerRow;
                    lowerRow = temporary;
                }
                horizontalWall[upperRow][column] = true;
            }
```

The Bareiss step divides by the previous pivot, which is exact for integer matrices.

```cpp
long long bareissDeterminant(int size) {
    if (size == 0) {
        return 1;
    }
    long long previousPivot = 1;
    for (int step = 0; step < size; ++step) {
        long long pivot = reduced[step][step];
        if (pivot == 0) {
            return 0;
        }
        for (int row = step + 1; row < size; ++row) {
            for (int column = step + 1; column < size; ++column) {
                __int128 numerator = static_cast<__int128>(reduced[row][column]) * pivot -
                                     static_cast<__int128>(reduced[row][step]) * reduced[step][column];
                reduced[row][column] = static_cast<long long>(numerator / previousPivot);
            }
        }
        previousPivot = pivot;
    }
    return reduced[size - 1][size - 1];
}
```

## Complexity

Let `V = W * H <= 25` be the number of plates.

| Phase | Time | Space |
|---|---|---|
| Build the Laplacian | `O(V)` | `O(V^2)` |
| Bareiss determinant | `O(V^3)` | `O(V^2)` |
| One case | `O(V^3)` | `O(V^2)` |

Total time is `O(V^3)` and total space is `O(V^2)`. Enumerating wall subsets would need `2^(2WH)` checks and is hopeless at the maximum size.
