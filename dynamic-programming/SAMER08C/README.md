# SAMER08C - Candy (SPOJ)

<https://www.spoj.com/problems/SAMER08C/>

## Problem

A grid of M rows and N columns holds boxes with candies. Picking a box gains its candies, empties every box in the rows immediately above and below, and empties the left and right neighbours in its own row. Maximise the total over all picks until the grid is empty.

| item | bound |
|---|---|
| M × N | 1 to 100000 |
| candies per box | 1 to 1000 |
| test cases | until the line `0 0` |

Sample:

```
5 5
1 8 2 1 9
1 7 3 5 2
1 2 10 3 10
8 4 7 9 1
7 1 3 1 6
0 0
```

Output:

```
54
```

## Idea

Two weighted independent-set DPs on paths. Inside one row, a picked column forbids only its immediate neighbours, so the row contributes the best non-adjacent column selection, computed by `max(skip, two back + value)`. Across rows, a picked row empties both neighbouring rows, so the chosen rows are non-adjacent and the row values feed the same recurrence.

## Why It Works

1. Picking any box empties the two neighbouring rows completely, so two picked boxes never lie in adjacent rows: the picked rows form an independent set of a path.
2. In a picked row, a box at column j empties only j-1 and j+1, so the picked columns form an independent set of a path and every such set is realisable.
3. The column recurrence keeps the best total for the row prefix with the last cell skipped or taken; the row recurrence does the same over row totals.
4. Any legal play decomposes into picked rows plus picked columns per row, and every such combination is playable, so the two exact DPs give the optimum.

## Code

```cpp
        long long take = skipTwo + candies;
        long long skip = skipOne;
        long long current = std::max(take, skip);
        skipTwo = skipOne;
        skipOne = current;
```

```cpp
      long long takeRow = bestTwoRowsBack + skipOne;
      long long skipRow = bestPreviousRow;
      long long currentRow = std::max(takeRow, skipRow);
      bestTwoRowsBack = bestPreviousRow;
      bestPreviousRow = currentRow;
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(M × N) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of boxes |
| space | constant; rows are streamed |
