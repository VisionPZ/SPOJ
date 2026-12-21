# AVOIDSOS — Avoiding SOS Grids (SPOJ)

<https://www.spoj.com/problems/AVOIDSOS/>

## Problem

Fill every empty cell of an N by M grid with `S` or `O` so that no row or column contains the three consecutive letters `SOS`. Count the valid completions, with some cells already fixed. Print each count modulo 1000000007.

The input starts with the test case count T. Each case starts with N and M, followed by N lines of M characters. A `.` is empty, and `S` or `O` is fixed. A blank line separates two cases.

| Item | Bound |
|---|---|
| Test cases T | 1 to 100 |
| Rows N, columns M | 1 to 8 |
| Answer | modulo 1000000007 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The sample input:

```
5
2 3
...
...

1 4
....

3 3
.O.
S.S
.O.

1 3
SOS

1 3
SOO
```

The sample output:

```
49
12
9
0
1
```

The fourth grid is already `SOS`, so it has zero completions.

## Idea

Think of a scanner moving cell by cell through the grid, like a clerk filling a ledger left to right, top to bottom. The only thing the clerk must remember is the last two entries in every column. Three letters `SOS` can only appear as three consecutive cells in one row or one column, so that memory is enough.

The program is a profile dynamic program (a DP whose state is a narrow slice of the grid). A state stores two bits per column, holding the last two letters written there, newest in the low bit. The current row's last two letters need no extra memory: they are the low bits of the two columns to the left. Each cell tries `S` or `O`, rejects the choice when it completes `SOS` in either direction, shifts the new letter into its column, and adds the ways to the next state.

Each state owns one number of partial fillings, and the transition costs `O(1)`, so one cell costs `O(active states)`. The state space is `4^min(N, M)`, at most 65536, and the `SOS` rule prunes many states. A brute force over all 2^(N*M) fillings costs 2^64 for an empty 8 by 8 grid.

The takeaway: a local pattern needs only a local memory, so the grid collapses to a few bits per column.

## Why It Works

1. Every `SOS` lies in one row or one column, so a new letter can only create a violation with the two letters before it in each direction.
2. Two bits per column record those two letters, newest in the low bit. The current row's last two letters are the low bits of the previous two columns, so the state is complete without row memory.
3. Encode `S` as 1 and `O` as 0. The pair `S,O` is the value 2, so choosing `S` is illegal exactly when a direction holds 2.
4. Shifting left drops the oldest letter and appends the new one: `((bits << 1) | chosen) & 3`.
5. Each state count is the number of partial fillings reaching it, and the choices at a cell are disjoint, so adding counts is exact.
6. After the last column of a row every column already holds its last two cells, so the next row starts with no cleanup.
7. A fixed cell allows one value, which only removes transitions and never adds any.
8. Transposing the grid keeps the answer, because rows and columns play symmetric roles, and it makes the profile as narrow as possible.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `columnBits` | the two cells above the current one in its column |
| `rowBits` | the low bits of the previous two columns |
| `chosen` | 1 for `S`, 0 for `O` |
| rejection | `chosen = 1` while `columnBits = 2` or `rowBits = 2` |
| `newState` | the state with column j shifted and the choice appended |
| answer | sum of all state counts after the last cell |

The table lists the complete state of the program at one cell.

A script trace of the third sample grid follows:

```
width 3, height 3, state space 64
cell (0,0) fixed=.  active states   2  ways    2
cell (0,1) fixed=O  active states   2  ways    2
cell (0,2) fixed=.  active states   3  ways    3
cell (1,0) fixed=S  active states   3  ways    3
cell (1,1) fixed=.  active states   6  ways    6
cell (1,2) fixed=S  active states   3  ways    3
cell (2,0) fixed=.  active states   4  ways    6
cell (2,1) fixed=O  active states   4  ways    6
cell (2,2) fixed=.  active states   3  ways    9
answer 9
```

The trace ends at 9, matching the judge.

## Code

**Input read.** `scanf` reads the test count, then each grid row as one token.

```cpp
        int rows = 0;
        int cols = 0;
        if (scanf("%d %d", &rows, &cols) != 2) return 0;
        vector<string> grid(rows);
        char buffer[16];
        for (int r = 0; r < rows; ++r) {
            if (scanf("%15s", buffer) != 1) return 0;
            grid[r] = buffer;
        }
```

Whitespace of any kind separates tokens, so blank lines, tabs and CRLF cost nothing. A row is at most 8 characters, inside the 16 byte buffer.

**Transpose.** The narrower side becomes the profile width.

```cpp
    if (width > height) {
        vector<string> transposed(width);
        for (int r = 0; r < width; ++r) {
            string line;
            for (int c = 0; c < height; ++c) line.push_back(cells[c][r]);
            transposed[r] = line;
        }
        cells = transposed;
        swap(height, width);
    }
```

Rows and columns are interchangeable for `SOS`, so the answer does not change. The state space becomes `4^width`, smallest when width is the smaller side.

**State decode.** One pass per active state reads the three relevant pairs.

```cpp
            for (int state : activeBuffer) {
                const int ways = dp[state] - 1;
                const int columnBits = (state >> columnShift) & 3;
                int rowBits = 0;
                if (column >= 1) rowBits = (state >> (columnShift - 2)) & 1;
                if (column >= 2) rowBits |= (((state >> (columnShift - 4)) & 1) << 1);
                const int baseState = state & ~columnMask;
                const int shiftedColumn = ((columnBits << 1) & 3) << columnShift;
```

The stored value is one plus the count, so zero means unreachable. The two row letters are the low bits of columns `j-1` and `j-2`, costing two shifts and masks.

**Choosing `O`.** Writing `O` never completes `SOS`.

```cpp
                if (canChooseO) {
                    const int newState = baseState | shiftedColumn;
                    const int stored = next[newState];
                    int value = (stored == 0 ? 0 : stored - 1) + ways;
                    if (value >= modValue) value -= modValue;
                    next[newState] = value + 1;
                    if (stored == 0) nextActiveBuffer.push_back(newState);
                }
```

The shift appends 0 to the column. The count is reduced with one subtraction, since both operands are below the modulus.

**Choosing `S`.** Writing `S` is skipped when a direction holds `S,O`.

```cpp
                if (canChooseS && columnBits != 2 && rowBits != 2) {
                    const int newState = baseState | shiftedColumn | (1 << columnShift);
                    const int stored = next[newState];
                    int value = (stored == 0 ? 0 : stored - 1) + ways;
                    if (value >= modValue) value -= modValue;
                    next[newState] = value + 1;
                    if (stored == 0) nextActiveBuffer.push_back(newState);
                }
```

The check `columnBits == 2` means the column holds `S` then `O`, so an `S` here would spell `SOS`. The row test is identical.

**Layer swap.** The next layer replaces the current one after the old layer is cleared.

```cpp
            for (int state : activeBuffer) dp[state] = 0;
            swap(dp, next);
            activeBuffer.swap(nextActiveBuffer);
```

Only touched states are cleared, so a cell costs `O(active states)` rather than `O(state space)`.

**Total.** Every remaining state is a complete valid grid.

```cpp
    int total = 0;
    for (int state : activeBuffer) {
        total += dp[state] - 1;
        if (total >= modValue) total -= modValue;
        dp[state] = 0;
    }
    return total;
```

The sum runs over the active states only, and it clears them for the next test case.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read one grid | `O(N * M)` | `O(N * M)` |
| Transpose | `O(N * M)` | `O(N * M)` |
| Cell transitions | `O(N * M * active states)` | `O(4^W)` |
| Final sum | `O(active states)` | `O(4^W)` |

Here `W = min(N, M)` and the active state count is at most `4^W`.

| Measure | Big O |
|---|---|
| Time | `O(N * M * 4^W)` |
| Space | `O(N * M + 4^W)` |

A brute force over all fillings is `O(2^(N*M))`, which is why the profile memory pays off.
