# DRAWM - Drawing Mountains (SPOJ)

<https://www.spoj.com/problems/DRAWM/>

## Problem

A discretized skyline is given by C + 1 heights H0 .. HC with |Hi - Hi+1| <= 1. Column i is one character: `_` when Hi = Hi+1, `/` when Hi < Hi+1, `\` when Hi > Hi+1. Each test case is drawn as a grid, followed by a line `***`, and the input ends with -1.

| item | bound |
|---|---|
| C | 1 to 70 |
| Hi | 0 to 30 |
| time limit | 1.919 s |
| source limit | 50000 B |

Sample:

```
8
1 2 3 2 3 3 2 1 0
3
1 0 0 1
-1
```

Output:

```
    _
 /\/ \
/     \
       \
***
\_/
***
```

## Idea

A character for column i is placed in row min(Hi, Hi+1), with an underscore at equal heights h placed in row h. Rows run from the maximum height down to 0; trailing spaces are trimmed from every line and empty rows are skipped.

## Why It Works

1. Each column depends only on its own pair of heights, so one pass over the pairs fills a (maxH + 1) x C grid.
2. A slash or backslash spans levels L and L + 1 and is drawn in the cell of row L = min(Hi, Hi+1); an underscore lies on the line of its height h, which is the row above, row h.
3. Adjacent heights differ by at most 1 and some height is 0, so every level below maxH is crossed by the path; only top rows can be empty, and skipping empty rows is exactly the "no empty lines" rule.
4. Cutting each line at its last non-space character removes trailing blanks while every column keeps its index, so the skyline stays left aligned and exactly C columns wide.
5. `***` after each grid and the loop that stops at -1 reproduce the required layout.

## Code

```cpp
  while (std::scanf("%d", &columns) == 1 && columns != -1) {
```

```cpp
      const char glyph = left == right ? '_' : (right > left ? '/' : '\\');
      rows[static_cast<std::size_t>(std::min(left, right))]
          [static_cast<std::size_t>(index)] = glyph;
```

```cpp
      const std::size_t end = row.find_last_not_of(' ');
      if (end == std::string::npos) {
        continue;
      }
      std::printf("%s\n", row.substr(0, end + 1).c_str());
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(C * maxH) | O(C * maxH) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1), at most 71 x 31 characters per case |
