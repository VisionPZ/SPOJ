# GREENLAN — Greens Land (SPOJ)

<https://www.spoj.com/problems/GREENLAN/>

## Problem

A square land has field cells and lake cells. A fence is the border of an axis aligned rectangle of cells. Count the fences whose four edges touch no lake cell.

Input starts with the test count. Each case gives N, then N rows of N characters. A dot marks a field cell, and an X marks a lake. Output one count per case.

| item | bound |
|---|---|
| test cases | 1 to 100 |
| land size N | 1 to 300 |
| cell character | `.` or `X` |
| judge limit | 1000 ms, 1536 MB |

An edge is shared by the cell inside the rectangle and the cell outside it. The fence touches a lake when either of those cells holds a lake. A lake strictly inside the rectangle touches nothing, and a lake placed diagonally outside a corner touches nothing.

Sample input:

```
4
3
...
.X.
...
3
X..
...
X..
6
......
......
......
......
......
......
5
.....
....X
.X...
.....
...XX
```

Sample output:

```
5
8
441
23
```

## Idea

Work with two families of lines. Horizontal line `L` runs between rows `L - 1` and `L`, and vertical line `C` runs between columns `C - 1` and `C`. A cell outside the land counts as a field cell.

A horizontal line is clear at a column when both cells beside it are fields. A vertical line is clear at a row when both cells beside it are fields. Each clear line set becomes one machine word mask, five words for N = 300.

Fix the top wall line `top` and the bottom wall line `bottom + 1`. The columns usable by both walls are the columns clear on both lines. Those columns form runs, and a blocked column ends a run. Inside one run the fence may start and end on any two clear vertical lines, so a run holding `k` clear lines contributes `k * (k - 1) / 2` fences.

Sweep the bottom wall downward for a fixed top. The side lines only drop out, so a run count never grows. Two shortcuts skip work that cannot change:

- When every row from `top` to `end - 1` repeats the same pattern, all those bands give the same count, so one count is multiplied by the band length.
- When rows `bottom - 1`, `bottom` and `bottom + 1` are all field rows, the next band repeats the current band, so the loop jumps to the next row holding a lake.

A small four entry memo keyed on the two masks catches periodic lands, where the same wall and side pair returns many times.

For the 3×3 sample with one lake in the center, columns are numbered 0 to 2 and vertical lines 0 to 3. A script over the stated model gives this table:

| band top, bottom | clear columns | clear side lines | fences |
|---|---|---|---|
| 0, 0 | 0, 2 | 0, 1, 2, 3 | 2 |
| 0, 1 | 0, 2 | 0, 3 | 0 |
| 0, 2 | 0, 1, 2 | 0, 3 | 1 |
| 1, 1 | 0, 2 | 0, 3 | 0 |
| 1, 2 | 0, 2 | 0, 3 | 0 |
| 2, 2 | 0, 2 | 0, 1, 2, 3 | 2 |

The six band counts add to 5, which is the sample answer.

## Why It Works

1. A fence edge touches a lake only when a lake sits in one of the two cells beside that edge.
2. The top edge lies between rows `top - 1` and `top`, so it is clean when row `top - 1` and row `top` are fields across the chosen columns.
3. The bottom edge follows the same rule with rows `bottom` and `bottom + 1`.
4. The left edge lies between columns `left - 1` and `left`, so it is clean when those two columns are fields across rows `top` to `bottom`.
5. A rectangle is valid when its columns sit inside one run and both of its side lines are clear in that run.
6. Each pair of clear side lines inside one run names one rectangle, so summing the pair counts over the runs counts every fence once.
7. A blocked column splits a band into independent runs, and no fence can cross it.
8. Side lines only leave as the bottom wall moves down, so the sweep stops once fewer than two lines remain.
9. Repeating rows and field rows leave both masks unchanged, which lets the loop add whole blocks of equal bands at once.

| name | meaning |
|---|---|
| `horizontalFree` | one mask per horizontal line, marking columns clear for a wall on that line |
| `verticalFree` | one mask per row, marking vertical lines clear for a side wall on that row |
| `columnValid` | one bit per column, the land width |
| `lineValid` | one bit per vertical line, the width plus one |
| `nextLakeRow` | first row at or below a row that holds a lake |
| `identEnd` | last row that repeats the pattern of a given row |
| `countBand` | pairs of clear side lines over the runs of one band |
| `bandCount` | `countBand` with a four entry memo |

## Code

**Reading.** One bulk read, then a hand scanner for integers.

```cpp
int readInteger() {
  while (scanPos < inputLength &&
         (inputData[scanPos] < '0' || inputData[scanPos] > '9')) {
    ++scanPos;
  }
  int value = 0;
  while (scanPos < inputLength && inputData[scanPos] >= '0' &&
         inputData[scanPos] <= '9') {
    value = value * 10 + (inputData[scanPos] - '0');
    ++scanPos;
  }
  return value;
}
```

**Row masks.** Each row becomes a mask. The loop reads eight characters per step and slides them into one word.

```cpp
int readLandRow(int rowIndex) {
  while (scanPos < inputLength && inputData[scanPos] <= ' ') {
    ++scanPos;
  }
  const char *source = inputData + scanPos;
  Word bits[maxWords];
  for (int word = 0; word < maxWords; ++word) {
    bits[word] = 0;
  }
  int column = 0;
  while (column + 8 <= landSize) {
    Word eight = static_cast<Word>(source[column] == '.') |
                 (static_cast<Word>(source[column + 1] == '.') << 1) |
                 (static_cast<Word>(source[column + 2] == '.') << 2) |
                 (static_cast<Word>(source[column + 3] == '.') << 3) |
                 (static_cast<Word>(source[column + 4] == '.') << 4) |
                 (static_cast<Word>(source[column + 5] == '.') << 5) |
                 (static_cast<Word>(source[column + 6] == '.') << 6) |
                 (static_cast<Word>(source[column + 7] == '.') << 7);
    bits[column >> 6] |= eight << (column & 63);
    column += 8;
  }
  while (column < landSize) {
    if (source[column] == '.') {
      bits[column >> 6] |= static_cast<Word>(1) << (column & 63);
    }
    ++column;
  }
  scanPos += landSize;
  int landCells = 0;
  for (int word = 0; word < maxWords; ++word) {
    landRow[rowIndex][word] = bits[word];
    landCells += __builtin_popcountll(bits[word]);
  }
  return landCells;
}
```

**Band count.** Blocked columns split the band into runs, and `runBase` carries the clear line count of the previous run so each run adds its pair count.

```cpp
int64_t countBand(const Mask wall, const Mask side) {
  int prefix = 0;
  int runBase = 0;
  int64_t total = 0;
  for (int word = 0; word <= lastLineWord; ++word) {
    Word sideBits = side[word];
    Word blocked = columnValid[word] & ~wall[word];
    while (blocked != 0) {
      int bit = __builtin_ctzll(blocked);
      Word lowMask = (bit == 63)
                         ? ~static_cast<Word>(0)
                         : ((static_cast<Word>(1) << (bit + 1)) - 1);
      int upToHere = prefix + __builtin_popcountll(sideBits & lowMask);
      total += pairCount(upToHere - runBase);
      runBase = upToHere;
      blocked &= blocked - 1;
    }
    prefix += __builtin_popcountll(sideBits & lineValid[word]);
  }
  total += pairCount(prefix - runBase);
  return total;
}
```

**Memo.** A tag picks one of four slots, and a full mask compare confirms the hit before the stored count is reused.

```cpp
int64_t bandCount(const Mask wall, const Mask side) {
  Word tag = maskTag(wall, side);
  int slot = static_cast<int>(tag & 3);
  if (memoTable[slot].count >= 0 && memoTable[slot].tag == tag) {
    bool same = true;
    for (int word = 0; word < maxWords; ++word) {
      if (memoTable[slot].side[word] != side[word] ||
          memoTable[slot].wall[word] != wall[word]) {
        same = false;
        break;
      }
    }
    if (same) {
      return memoTable[slot].count;
    }
  }
  int64_t value = countBand(wall, side);
  for (int word = 0; word < maxWords; ++word) {
    memoTable[slot].wall[word] = wall[word];
    memoTable[slot].side[word] = side[word];
  }
  memoTable[slot].tag = tag;
  memoTable[slot].count = value;
  return value;
}
```

**Sweep.** Each top line starts with the full side mask of its row, and the repeat and field row shortcuts advance the bottom wall in blocks.

```cpp
  int64_t total = 0;
  for (int top = 0; top < landSize; ++top) {
    Mask side;
    Mask wall;
    for (int word = 0; word < maxWords; ++word) {
      side[word] = verticalFree[top][word];
      wall[word] = horizontalFree[top][word] & horizontalFree[top + 1][word];
    }
    int sideCount = 0;
    for (int word = 0; word <= lastLineWord; ++word) {
      sideCount += __builtin_popcountll(side[word]);
    }
    if (sideCount < 2) {
      continue;
    }
    int64_t bandTotal = bandCount(wall, side);
    total += bandTotal;
    int end = identEnd[top];
    if (end > top) {
      total += bandTotal * (end - 1 - top);
    }
    int bottom = (end > top) ? end : top + 1;
    while (bottom < landSize) {
      for (int word = 0; word <= lastLineWord; ++word) {
        Word lost = side[word] & ~verticalFree[bottom][word];
        sideCount -= __builtin_popcountll(lost);
        side[word] &= verticalFree[bottom][word];
      }
      if (sideCount < 2) {
        break;
      }
      for (int word = 0; word < maxWords; ++word) {
        wall[word] = horizontalFree[top][word] & horizontalFree[bottom + 1][word];
      }
      bandTotal = bandCount(wall, side);
      total += bandTotal;
      int lastSame = nextLakeRow[bottom - 1] - 2;
      if (lastSame > bottom) {
        total += bandTotal * (lastSame - bottom);
        bottom = lastSame + 1;
      } else {
        ++bottom;
      }
    }
  }
  return total;
}```

## Complexity

| phase | cost |
|---|---|
| row read and masks | O(N²) |
| repeats and field rows | O(N) per case |
| band count | O(N / 64) words plus one step per blocked column |
| sweep | O(N²) bands, each a word scan |

| measure | Big O |
|---|---|
| time per case, worst | O(N³ / 64) |
| time per case, all field | O(N²) |
| time per case, all lake | O(N²) |
| space | O(N) masks of five words |

The answer for a land without lakes is a closed form, `(N(N+1)/2)²`, so that case costs one multiply. Checking every border cell of every rectangle would cost O(N⁵), while the mask sweep never rescans a border.
