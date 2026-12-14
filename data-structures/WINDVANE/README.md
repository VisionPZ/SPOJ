# WINDVANE - Wind vane (SPOJ)

<https://www.spoj.com/problems/WINDVANE/>

## Problem

An `m x n` city holds one wind vane per unit cell, each pointing `N`, `E`, `S` or `W`. Two commands follow: `C x1 y1 x2 y2 d` rotates every vane in the sub-matrix `[x1..x2] x [y1..y2]` by `d` quarter-turns (`0` clockwise, `1` anticlockwise), and `D x y` asks for the current direction at one cell. Print the answer for every `D` command.

| item | bound |
|---|---|
| rows m | 1 to 1000 |
| columns n | 1 to 1000 |
| commands c | 1 to 10000 |
| coordinates | 1 to 1000, `x1 <= x2`, `y1 <= y2` |

Sample:

```
5 5
ESWNE
NWWWN
EEESE
SSWSN
SNWEN
5
C 2 1 4 1 1
D 3 1
D 3 3
C 2 1 5 2 0
D 3 1
```

Output:

```
N
E
E
```

## Idea

Track only how many quarter-turns each cell has received. A rotation of a rectangle is a range add of `+1` (clockwise) or `-1` (anticlockwise), and a query is the point value of that accumulated field modulo 4, applied to the initial letter. Range add plus point query is a 2D difference array: a rectangle becomes four corner updates, and a point value is the prefix sum. A 2D Fenwick tree maintains that difference array in `O(log m log n)` per corner, so each command costs `O(log m log n)` instead of `O(m n)`.

## Why It Works

1. Rotating a vane four times returns it to its start, so a cell's state is its initial letter shifted by the net quarter-turn count mod 4.
2. Adding `delta` on `[x1..x2] x [y1..y2]` equals adding `delta` at `(x1, y1)`, `-delta` at `(x1, y2+1)` and `(x2+1, y1)`, and `delta` at `(x2+1, y2+1)` in the difference array.
3. The prefix sum of the difference array up to `(x, y)` is exactly the total rotation of that cell.
4. `NESW` is the clockwise cycle, so shifting the index by the prefix sum mod 4 gives the current direction.

## Code

```cpp
    auto update = [&](int x, int y, int delta) {
      if (x < 1 || x > rows + 1 || y < 1 || y > cols + 1) return;
      for (int i = x; i <= rows + 1; i += i & -i) {
        for (int j = y; j <= cols + 1; j += j & -j) {
          tree[static_cast<std::size_t>(i) * stride + j] += delta;
        }
      }
    };
```

```cpp
        int delta = direction == 0 ? 1 : -1;
        update(x1, y1, delta);
        update(x1, y2 + 1, -delta);
        update(x2 + 1, y1, -delta);
        update(x2 + 1, y2 + 1, delta);
```

```cpp
        shift %= 4;
        if (shift < 0) shift += 4;
```

## Complexity

| phase | time | space |
|---|---|---|
| build | O(m n) | O(m n) |
| one `C` command | O(log m log n) | O(1) |
| one `D` command | O(log m log n) | O(1) |
| all commands | O(c log m log n) | O(m n) |
