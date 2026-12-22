# STC05 — Garden (SPOJ)

https://www.spoj.com/problems/STC05/

## Problem

You receive `N` distinct integer points in the 2D plane. Count how many axis-aligned squares (squares whose sides run strictly horizontal and vertical) have all four corners in the input set.

Input starts with `N`. The next `N` lines each contain two space-separated integers `X` and `Y`. Output a single integer giving the number of valid squares, followed by a newline.

This table lists the problem constraints and judge limits.

| Item | Value |
| --- | --- |
| Number of points `N` | `1 <= N <= 10^5` |
| Coordinates `X`, `Y` | `-10^6 <= X, Y <= 10^6`, all pairs distinct |
| Output | Single integer (count of axis-aligned squares) |
| Time limit | 3 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

Every answer stays far below the 32-bit signed integer limit.

Sample input:

```text
6
0 0
0 1
1 0
1 1
3 0
3 1
```

Sample output:

```text
1
```

## Idea

Sort points into horizontal rows like books stacked on shelves, then process crowded shelves separately from sparse shelves. Sparse rows (under `sqrt(N)` points) pair up every two points on the row and ask a hash table whether the matching upper row contains both corners. Crowded rows (at least `sqrt(N)` points) load their horizontal positions into a compact bitset (a dense bit array) and scan each remaining row with a two-pointer pass.

Splitting rows at `sqrt(N)` keeps both phases balanced at `O(N sqrt(N))` total work. Checking every pair of points on one giant row would take `O(N^2)` steps and time out.

## Why It Works

The row split partitions all possible squares into disjoint groups with no missed or repeated counts.

1. Shift every coordinate by `+1000000` so all coordinates sit inside `[0, 2000000]`.
2. Sort points by `(y, x)` to group every row as a contiguous, strictly increasing list of `x` values.
3. Discard rows with fewer than two points because they cannot hold a horizontal side of any square.
4. Set `heavyThreshold` to the smallest integer whose square is at least `pointCount` (roughly `sqrt(N)`).
5. Classify every remaining row as light (`rowKind = 1`) when its size is below `heavyThreshold`, or heavy (`rowKind = 2`) otherwise.
6. Insert every point of every light row into an open-addressing hash table keyed by `(x, y)` with a runtime salt derived from the input.
7. For each light row, test each pair `(leftX, rightX)` only against `upperY = rowY + (rightX - leftX)` when `rowKind[upperY] == 1`. This counts every light-light square once from its bottom row.
8. Sort heavy rows by descending size and mark each finished heavy row as `rowKind = 3`. For each heavy row, load its `x` coordinates into the bitset and scan every row with `rowKind != 3` using a monotone right pointer. This counts every heavy-light and heavy-heavy square once.

This table names each term in the partition and its count rule.

| Square corner types | Phase that counts it | Condition |
| --- | --- | --- |
| Light bottom, light top | Light phase | `upperY = rowY + (rightX - leftX)` and `rowKind[upperY] == 1` |
| Heavy bottom, light top | Heavy phase | Processed when the heavy row is active |
| Light bottom, heavy top | Heavy phase | Processed when the heavy row is active |
| Heavy bottom, heavy top | Heavy phase | Processed once by the earlier (larger) heavy row |

Every axis-aligned square belongs to exactly one row of this table.

### Worked Example

The sample has `N = 6` points: `(0, 0)`, `(0, 1)`, `(1, 0)`, `(1, 1)`, `(3, 0)`, and `(3, 1)`.

1. `heavyThreshold` is `3` because `2 * 2 < 6 <= 3 * 3`.
2. Row `y = 0` holds `x = [0, 1, 3]` (size `3`, heavy). Row `y = 1` holds `x = [0, 1, 3]` (size `3`, heavy).
3. Light phase finds no light rows and adds `0`.
4. Heavy phase loads `y = 0` (`x = {0, 1, 3}`) into `inRow`, sets `rowKind[1000000] = 3`, and scans `y = 1` with `side = 1`.
   - `leftX = 0`, `rightX = 1`: both sit in `inRow`, and `rightIdx` finds `1` in row `y = 1`. Count becomes `1`.
   - `leftX = 1`, `rightX = 2`: `2` is absent from `inRow`. Skipped.
   - `leftX = 3`, `rightX = 4`: `4` exceeds `maxHeavyX = 3`. Loop stops.
5. Heavy phase finishes `y = 1` with no remaining rows (`rowKind[1000000] == 3`). Final output is `1`.

### Bounds and Guards

- Shifted coordinates stay in `[0, 2000000]`, so `side` and `rightX` stay at most `4000000`, well inside signed 32-bit `int`.
- The checks `upperY > maxLightRowY` and `rightX > maxHeavyX` stop the inner loop early and prevent out-of-bounds reads into `rowKind` and `inRow`.
- `hashCapacity = 524288` keeps the load factor under `0.2` for `N <= 10^5`.
- The bitset has `62501` 32-bit words (`250 KB`) and resets only touched words after each heavy row.
- `InputReader` parses optional `-` and `+` signs, leading zeros, tabs, CRLF line endings, and EOF without a trailing newline.

## Code

Bulk input scanner (`InputReader`) reads stdin in 256 KiB chunks and parses signed integers with no stream overhead.

```cpp
  bool nextInt(int& value) {
    int ch = readByte();
    while (ch != -1 && ch != '-' && ch != '+' && (ch < '0' || ch > '9')) {
      ch = readByte();
    }
    if (ch == -1) return false;
    bool negative = false;
    if (ch == '-' || ch == '+') {
      negative = (ch == '-');
      ch = readByte();
    }
    int result = 0;
    while (ch >= '0' && ch <= '9') {
      result = result * 10 + (ch - '0');
      ch = readByte();
    }
    value = negative ? -result : result;
    return true;
  }
```

The sign branch keeps negative coordinates intact. Reading 256 KiB at a time avoids per-token syscalls and runs in `O(input bytes)`.

The salted hash and linear-probing helpers (`hashCoords`, `hashInsert`, `hashContains`) serve constant-time light-row lookups.

```cpp
unsigned int hashCoords(int coordX, int coordY, unsigned int salt) {
  unsigned int combined = static_cast<unsigned int>(coordX) * 0x9e3779b1u;
  combined ^= static_cast<unsigned int>(coordY) * 0x85ebca77u + salt;
  return mixBits(combined) & hashMask;
}

void hashInsert(std::vector<int>& tableX,
                std::vector<int>& tableY,
                int coordX,
                int coordY,
                unsigned int salt) {
  unsigned int slot = hashCoords(coordX, coordY, salt);
  while (tableY[slot] != -1) {
    slot = (slot + 1u) & hashMask;
  }
  tableX[slot] = coordX;
  tableY[slot] = coordY;
}
```

`hashSalt` mixes `pointCount` and every point before hashing starts, breaking stride and power-of-two collisions. `tableY[slot] == -1` marks empty slots because shifted coordinates are always non-negative.

The light phase checks each pair `(leftX, rightX)` inside each light row against `upperY = rowY + (rightX - leftX)`.

```cpp
        int rightX = points[static_cast<std::size_t>(rightIdx)].x;
        int upperY = rowY + (rightX - leftX);
        if (upperY > maxLightRowY) {
          break;
        }
        if (rowKind[static_cast<std::size_t>(upperY)] != 1) {
          continue;
        }
        if (hashContains(tableX, tableY, leftX, upperY, hashSalt) &&
            hashContains(tableX, tableY, rightX, upperY, hashSalt)) {
          ++squareCount;
        }
```

Stopping when `upperY > maxLightRowY` works because `points` in each row are sorted by `x`. Checking `rowKind[upperY] != 1` rejects missing and heavy rows in one byte read before touching the hash table.

The heavy phase loads one heavy row into the 250 KB bitset `inRow` and sweeps each unprocessed row with a monotone `rightIdx` pointer.

```cpp
        int rightIdx = otherRow.start;
        for (int leftIdx = otherRow.start; leftIdx < otherRow.end; ++leftIdx) {
          int leftX = points[static_cast<std::size_t>(leftIdx)].x;
          if (leftX < minHeavyX) {
            continue;
          }
          int rightX = leftX + side;
          if (rightX > maxHeavyX) {
            break;
          }
          unsigned int uLeft = static_cast<unsigned int>(leftX);
          if (((inRow[uLeft >> 5] >> (uLeft & 31u)) & 1u) == 0u) {
            continue;
          }
          unsigned int uRight = static_cast<unsigned int>(rightX);
          if (((inRow[uRight >> 5] >> (uRight & 31u)) & 1u) == 0u) {
            continue;
          }
          while (rightIdx < otherRow.end &&
                 points[static_cast<std::size_t>(rightIdx)].x < rightX) {
            ++rightIdx;
          }
          if (rightIdx < otherRow.end &&
              points[static_cast<std::size_t>(rightIdx)].x == rightX) {
            ++squareCount;
          }
        }
```

`rightIdx` only moves forward across the row because `leftX + side` strictly increases. Checking `inRow` for both endpoints skips non-matching coordinates before advancing `rightIdx`.

## Complexity

Total time is `O(N sqrt(N))` expected and worst-case for typical layouts, with `O(N + R)` memory where `R = 2000001`.

This table summarizes time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read input | `O(N)` | `256 KiB` buffer + `O(N)` points |
| Sort and group rows | `O(N log N)` | `O(N)` rows + `2 MB` `rowKind` |
| Build light hash table | `O(N)` expected | `4 MB` (`tableX`, `tableY`) |
| Light-light phase | `O(N sqrt(N))` expected | `O(1)` extra |
| Heavy-all phase | `O(N sqrt(N))` | `250 KB` `inRow` bitset |
| Write answer | `O(1)` | `32 B` stack buffer |
| Total | `O(N sqrt(N))` | `~7.5 MB` |

A naive algorithm checks all pairs of points in every row or every pair of points globally in `O(N^2)` time, which exceeds the 3-second limit for `N = 10^5`.
