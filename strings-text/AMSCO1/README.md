# AMSCO1 - The AMSCO cipher (SPOJ)

<https://www.spoj.com/problems/AMSCO1/>

## Problem

The plaintext is written into a grid of alternating digraphs and single letters, starting with a digraph, and the columns are then read in the order given by a numeric key. Each input line holds a key and a plaintext, and lines continue until EOF. Print one ciphertext per line, without spaces.

| item | bound |
|---|---|
| input lines | fewer than 1000 |
| key length | at most 9 |
| plaintext length | at most 250 |
| plaintext letters | `A`-`Z` only |

Sample input:

```
41325 INCOMPLETECOLUMNARWITHALTERNATINGSINGLELETTERSANDDIGRAPHS
```

Sample output:

```
CECRTEGLENPHPLUTNANTEIOMOWIRSITDDSINTNALINESAALEMHATGLRGR
```

## Idea

Fill the grid cell by cell: a cell is one letter wide or two letters wide, the widths alternate 2, 1, 2, 1, ... across the whole grid, and the first cell is a digraph. A row has `k` cells, so the width at the start of the next row flips exactly when `k` is odd. Afterwards read the columns in ascending key order.

Appending each group directly to its column string builds the same result as materialising the grid, and the key permutation guarantees every column is emitted once.

## Why It Works

1. Each row consumes exactly `k` cells, so the alternation parity at the next row start changes iff `k` is odd.
2. Within a row the width of cell `c` is 2 when `(c + rowStart)` is even and 1 otherwise.
3. The last group is clipped to the remaining letters, which reproduces the incomplete final row.
4. Column strings receive cells in row order, so each one is exactly a column of the grid read top to bottom.
5. Iterating digits `1..k` and matching them against the key emits all columns in the transposition order.

| term | meaning |
|---|---|
| `columnCount` | number of columns, equal to the key length |
| `rowStart` | parity of the first group in the current row |
| `take` | width of the current cell, 2 or 1 |
| `columns` | letters collected for each column |

## Code

Grid filling, one group at a time into its column:

```cpp
        while (position < length) {
            for (int column = 0; column < columnCount && position < length; ++column) {
                int take = ((column + rowStart) % 2 == 0) ? 2 : 1;
                if (take > length - position) {
                    take = length - position;
                }
                columns[static_cast<std::size_t>(column)].append(plain + position, static_cast<std::size_t>(take));
                position += take;
            }
            if (columnCount % 2 == 1) {
                rowStart = 1 - rowStart;
            }
        }
```

Reading the columns in key order:

```cpp
        for (int digit = 1; digit <= columnCount; ++digit) {
            for (int column = 0; column < columnCount; ++column) {
                if (key[column] - '0' == digit) {
                    std::fputs(columns[static_cast<std::size_t>(column)].c_str(), stdout);
                    break;
                }
            }
        }
```

Token input, checked on both reads:

```cpp
    while (std::scanf("%15s", key) == 1) {
        if (std::scanf("%511s", plain) != 1) {
            break;
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| one line | O(L) | O(L) |
| whole input | O(total plaintext) | O(L) for the largest line |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(L) per line |
