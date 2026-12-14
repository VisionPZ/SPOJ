# HEXBOARD - Hexagonal Board (SPOJ)

<https://www.spoj.com/problems/HEXBOARD/>

## Problem

Draw a hexagonal board of side N as ASCII art, with N cells on each of the 6 sides, using only spaces, `_`, `/` and `\`. There must be no trailing spaces and no empty lines. Each board is followed by a line with exactly three asterisks. The input is a sequence of sizes terminated by -1.

| item | bound |
|---|---|
| N | 1 to 20 |
| board width | 4N-1 columns |
| board height | 4N-1 rows |
| terminator | -1 |

Sample input:

```
1
3
-1
```

Sample output:

```
 _
/ \
\_/
***
     _
   _/ \_
 _/ \_/ \_
/ \_/ \_/ \
\_/ \_/ \_/
/ \_/ \_/ \
\_/ \_/ \_/
/ \_/ \_/ \
\_/ \_/ \_/
  \_/ \_/
    \_/
***
```

## Idea

The board is the union of all cells of a hexagonal region of side N. Each cell is the glyph `_` over `/ \` over `\_/`, placed on a triangular lattice: cell (i, j) with max(|i|, |j|, |i+j|) <= N-1 has its top at row 2i+j+2N-2 and column 2j+2N-1 of a (4N-1) by (4N-1) canvas. Shared edges are written twice with the same character, so drawing every cell independently yields the exact tiling. Trailing spaces are removed from each row afterwards.

## Why It Works

1. The cells of a hexagon of side N are exactly the axial pairs (i, j) with max(|i|, |j|, |i+j|) <= N-1, which is 3N(N-1)+1 cells.
2. Neighbouring cells that share an edge write the same character at the same canvas position: the horizontal edge is the `_` of the lower cell's top and of the upper cell's bottom, and the slanted edges coincide for the six neighbours N, S, NE, NW, SE, SW.
3. An edge position is either a vertex or the midpoint of an edge with a fixed orientation, so no position ever receives two different characters.
4. The tops span rows -(2N-2) to 2N-2 and the glyph adds two rows below, giving exactly 4N-1 rows; the columns span -(2N-2) to 2N-2 shifted by 2N-1 with one column on each side, giving exactly 4N-1 columns.
5. Every row of the hexagonal region is non-empty, so after trimming trailing spaces no empty line appears.

## Code

```cpp
  while (std::scanf("%d", &size) == 1 && size != -1) {
```

```cpp
        canvas[row][center] = '_';
        canvas[row + 1][center - 1] = '/';
        canvas[row + 1][center + 1] = '\\';
        canvas[row + 2][center - 1] = '\\';
        canvas[row + 2][center] = '_';
        canvas[row + 2][center + 1] = '/';
```

```cpp
      while (!line.empty() && line.back() == ' ') line.pop_back();
```

## Complexity

| phase | time | space |
|---|---|---|
| one board | O(N^2) | O(N^2) |
| glyph writes | 6 per cell, 3N(N-1)+1 cells | (4N-1)^2 characters |

| measure | Big O |
|---|---|
| time | O(N^2) per board |
| space | O(N^2) |
