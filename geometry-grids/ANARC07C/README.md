# ANARC07C - Rotating Rings (SPOJ)

<https://www.spoj.com/problems/ANARC07C/>

## Problem

A square grid of size N is made of concentric rings, one inside the other. It is sorted when it holds the values 1 to N² in row-major order. Given a grid, decide whether it can be sorted using only rotations of its rings, independently per ring, in either direction.

| item | bound |
|---|---|
| N | 1 to 1000 |
| grid values | natural numbers up to 1000000 |
| test cases | until a dummy case with N = 0 |
| output | `k. YES` or `k. NO` per case |

Sample:

```
4
9 5 1 2
13 7 11 3
14 6 10 4
15 16 12 8
3
1 2 3
5 6 7
8 9 4
0
```

Output:

```
1. YES
2. NO
```

## Idea

Rotating a ring is exactly a cyclic shift of the values along that ring's perimeter. Rings never exchange cells, so the grid is sortable iff every ring on its own is a rotation of the corresponding ring of the sorted grid. Walk each ring clockwise from its top-left corner and compare its sequence with the target sequence: the target ring values are all distinct, so the position of the first observed value fixes the only possible shift, and one pass checks the rest.

## Why It Works

1. A rotation by k places maps each perimeter cell to the cell k steps along the ring, which is a cyclic shift of the perimeter sequence.
2. Rotations act inside a single ring, so different rings are independent and can be fixed one at a time.
3. In the sorted grid every cell holds a distinct value, so each target ring sequence has distinct entries and `observed[0]` matches at most one target index.
4. If every entry matches the target at that single offset, the observed sequence is exactly that rotation; if any entry differs, no other offset can work, because any valid rotation would have to map `observed[0]` to the same target index.

## Code

```cpp
void ringCell(int ring, int side, int step, int& row, int& column) {
  const int edge = side - 1;
  if (step < edge) {
    row = ring;
    column = ring + step;
  } else if (step < 2 * edge) {
    row = ring + step - edge;
    column = ring + edge;
  } else if (step < 3 * edge) {
    row = ring + edge;
    column = ring + edge - (step - 2 * edge);
  } else {
    row = ring + edge - (step - 3 * edge);
    column = ring;
  }
}
```

```cpp
      int offset = -1;
      for (int index = 0; index < length; ++index) {
        if (target[static_cast<std::size_t>(index)] == observed[0]) {
          offset = index;
          break;
        }
      }
      if (offset < 0) {
        possible = false;
        continue;
      }
      for (int step = 0; step < length; ++step) {
        if (observed[static_cast<std::size_t>(step)] !=
            target[static_cast<std::size_t>((offset + step) % length)]) {
          possible = false;
          break;
        }
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(N²) | O(N²) grid plus O(N) ring buffers |

| measure | Big O |
|---|---|
| time | sum of ring perimeters, i.e. N² per case |
| space | one N² integer grid, at most 4 MB |
