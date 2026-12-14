# EDGE - Edge (SPOJ)

<https://www.spoj.com/problems/EDGE/>

## Problem

A folded sheet of paper is unfolded and its longer edge is seen as a polyline of 10-unit segments. Each fold is classified `A` (clockwise turn) or `V` (counter-clockwise turn). For every input line, draw that edge in PostScript: start at `(300, 420)` with `moveto`, place the first turn at `(310, 420)`, then emit one `x y lineto` per turn, and close each drawing with `stroke` and `showpage`.

| item | bound |
|---|---|
| edge string | nonempty, fewer than 200 characters |
| test cases | one per line, until end of file |
| coordinates | multiples of 10, within 300 ± 199·10 |

Sample:

```
V
AVV
```

Output:

```
300 420 moveto
310 420 lineto
310 430 lineto
stroke
showpage
300 420 moveto
310 420 lineto
310 410 lineto
320 410 lineto
320 420 lineto
stroke
showpage
```

## Idea

Keep the current point and a heading index over the four directions east, north, west, south. Each character is a quarter turn: `V` rotates counter-clockwise, `A` clockwise. After rotating, step 10 units and print the new point. The first segment is fixed: `moveto` at `(300, 420)`, then `lineto` at `(310, 420)` with heading east.

## Why It Works

1. A fold turns the edge by exactly 90 degrees, so the heading is one of four directions with step vectors `(1,0)`, `(0,1)`, `(-1,0)`, `(0,-1)`; indexing them 0 to 3 makes every turn an addition modulo 4.
2. In PostScript the y axis points up, so `V` (counter-clockwise) is `+1` and `A` (clockwise) is `-1` modulo 4; the sample confirms both: `V` goes from `(310,420)` up to `(310,430)`, and `AVV` walks `(310,410)`, `(320,410)`, `(320,420)`.
3. Consecutive turn points are 10 units apart, so adding the heading vector times 10 per character reproduces every point the statement asks for.
4. The state is one point and one heading, so each line is processed in constant space; reading tokens until EOF covers any number of test cases and any line ending.

| term | meaning |
|---|---|
| `direction` | heading index, 0 = east, 1 = north, 2 = west, 3 = south |
| `dx`, `dy` | step vector of each heading |

## Code

```cpp
  while (std::scanf("%255s", token) == 1) {
```

```cpp
    std::printf("%d %d moveto\n", x, y);
    x += 10;
    std::printf("%d %d lineto\n", x, y);
```

```cpp
      if (*p == 'V') {
        direction = (direction + 1) % 4;
      } else {
        direction = (direction + 3) % 4;
      }
      x += 10 * dx[direction];
      y += 10 * dy[direction];
      std::printf("%d %d lineto\n", x, y);
```

## Complexity

| phase | time | space |
|---|---|---|
| one edge of length L | O(L) | O(1) |
| whole input | O(total characters) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1) |
