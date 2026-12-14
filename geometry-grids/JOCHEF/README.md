# JOCHEF - Farmer Sepp (SPOJ)

<https://www.spoj.com/problems/JOCHEF/>

## Problem

An M×N field of hay ('H') and cows ('C') is given with a factor F. Find the largest rectangular part containing no cow and print its area times F. Several test cases follow each other and the input ends with `0 0`.

| item | bound |
|---|---|
| M, N | 1 to 4000 |
| F | 0 to 1000000 |
| output | up to 1.6·10¹³ |
| source limit | 50000 B |

Sample:

```
9 10 1
CHCHHHCCCC
CCHCHCHHHC
CCHCHHCCCC
CHHHHHCHHH
CHCHHHCCCH
CCCCHHHCHH
HHHCCHCCCC
HCHHHHCCCH
CHHCCCCHHC
0 0
```

Output:

```
8
```

## Idea

Scan the rows top to bottom and keep, for every column, the number of consecutive hay cells ending at the current row. That column profile is a histogram, and the largest all-hay rectangle whose bottom edge is this row is the largest rectangle in this histogram. A monotone stack of `(height, start)` pairs computes it in amortized O(N) per row. The maximum over all rows is the largest hay rectangle, and multiplying by F converts it to field size.

## Why It Works

1. Every all-hay rectangle has a bottom row r, and its height is at most the histogram height of each of its columns at row r, so it cannot exceed the histogram maximum of row r.
2. The stack holds increasing heights together with the leftmost index each height can extend to; when a lower height arrives, every popped bar has found its widest span, so its best area is recorded exactly once.
3. A final drain with the right border at N closes the spans of the bars still on the stack.
4. The maximum over all rows therefore equals the largest all-hay rectangle, and the area times F fits in 64 bits (1.6·10¹³).

## Code

```cpp
        int current = row[index] == 'H' ? heights[index] + 1 : 0;
        heights[index] = current;
```

```cpp
        while (top > 0 && heights[stackPosition[top - 1]] >= current) {
          int position = stackPosition[top - 1];
          int start = stackLeft[top - 1];
          int area = heights[position] * (index - start);
          if (area > best) best = area;
          left = start;
          top--;
        }
```

```cpp
    std::printf("%lld\n", static_cast<long long>(best) * factor);
```

## Complexity

| phase | time | space |
|---|---|---|
| one row | O(N) amortized | O(N) |
| one test case | O(M·N) | O(N) |

| measure | Big O |
|---|---|
| time | linear in the grid |
| space | O(N) |
