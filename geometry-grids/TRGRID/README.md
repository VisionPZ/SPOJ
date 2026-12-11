# TRGRID - Grid (SPOJ)

<https://www.spoj.com/problems/TRGRID/>

## Problem

Start at the top left of an N by M grid facing right, walk one square at a time, turn right at the boundary or a visited square, and stop after visiting all squares. Print the facing direction at the end (R, L, U or D).

| item | bound |
|---|---|
| cases T | up to 10000 |
| N, M | up to 10^9 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
4
1 1
2 2
3 1
3 3
```

Output:

```
R
L
D
R
```

## Idea

The walk peels the outer ring and then repeats the same problem on the inner grid entered at its top-left corner facing right. So subtract 2 from both dimensions as long as both exceed 2, then read the answer from the small remainder: one row gives R, one column gives D, two rows give L, two columns give U.

## Why It Works

1. Walking the ring of an N by M grid ends at the cell just inside the left edge facing up, then a right turn enters the inner grid facing right, exactly the original problem on N-2 by M-2.
2. Repeating the reduction leaves a grid with a dimension at most 2, whose walk is easy: a row goes right, a column goes down, two rows end moving left along the second row, two columns end moving up along the left column.
3. The number of reductions is `min((N-1)/2, (M-1)/2)` in closed form, so huge dimensions are O(1).

| term | meaning |
|---|---|
| `layers` | number of peeled rings |
| `rows`, `columns` | the reduced remainder |

## Code

```cpp
    const long long layers = std::min((rows - 1) / 2, (columns - 1) / 2);
    rows -= 2 * layers;
    columns -= 2 * layers;
    char direction;
    if (rows == 1) {
      direction = 'R';
    } else if (columns == 1) {
      direction = 'D';
    } else if (rows == 2) {
      direction = 'L';
    } else {
      direction = 'U';
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(T) |
| space | O(1) |
