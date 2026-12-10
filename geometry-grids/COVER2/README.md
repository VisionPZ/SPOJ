# COVER2 — 3D Cover (SPOJ)

<https://www.spoj.com/problems/COVER2/>

## Problem

Given n axis-parallel cubes by center (x, y, z) and half-side r, find the volume of their union.

Input is m cases, each n followed by n quadruples. Output one integer per case.

| item | bound |
|---|---|
| cubes n | 1 to 100 |
| center coordinate | -1000 to 1000 |
| half-side r | 1 to 200 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1
3
0 0 0 3
1 -1 0 1
19 3 5 6
```

Output:

```
1944
```

## Idea

Compress all cube boundary coordinates on each axis (at most 200 values per axis), so the space becomes a grid of boxes whose union volume is easy to add up. Mark each cube's index range in a 3D difference array, take the 3D prefix sum, and every box with a positive count is covered; add its side products.

## Why It Works

1. Every cube edge lies on a compressed boundary, so each grid box is either entirely inside a cube or entirely outside all of them.
2. The 3D difference array adds 1 to a cube's index range with 8 corner updates; the 3D prefix sum then gives each box's coverage count.
3. Boxes with count above zero are exactly the covered region, and their volumes partition it.
4. Coordinates span at most 2400 per axis, so the volume needs 64-bit integers.

| term | meaning |
|---|---|
| `xs`, `ys`, `zs` | sorted unique boundary coordinates per axis |
| `difference` | 3D coverage difference array |
| `xIndex` and friends | coordinate to compressed index, direct table |

## Code

**Marking one cube.** Eight corner updates encode the box.

```cpp
      difference[x0][y0][z0] += 1;
      difference[x1][y0][z0] -= 1;
      difference[x0][y1][z0] -= 1;
      difference[x0][y0][z1] -= 1;
      difference[x1][y1][z0] += 1;
      difference[x1][y0][z1] += 1;
      difference[x0][y1][z1] += 1;
      difference[x1][y1][z1] -= 1;
```

**Prefix sums and the volume.** After the three nested prefix passes, each box's count says whether it is covered.

```cpp
    long long volume = 0;
    for (int x = 0; x + 1 < xCount; x++) {
      for (int y = 0; y + 1 < yCount; y++) {
        for (int z = 0; z + 1 < zCount; z++) {
          if (difference[x][y][z] > 0) {
            volume += static_cast<long long>(xs[x + 1] - xs[x]) *
                      (ys[y + 1] - ys[y]) * (zs[z + 1] - zs[z]);
          }
        }
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| compression | O(n log n) | O(n) |
| difference and prefix | O(n^3) | O(n^3) |

| measure | Big O |
|---|---|
| time | O(n^3) per case |
| space | O(n^3) |

With at most 201 boundaries per axis the grid is at most 8 million boxes.
