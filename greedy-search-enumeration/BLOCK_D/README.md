# BLOCK_D — Blocks

<https://www.spoj.com/problems/BLOCK_D/>

## Problem

Short version: a grid of colored blocks, and one tap deletes the whole same-color blob under your finger; the rest falls down, empty columns close up, and you want the fewest taps that leave the grid empty, or -1 when no tap sequence can clear it.

The grid is at most 8 by 8, the colors are the letters `a` to `e`, and a file holds at most 10 grids.

| item | bound |
|---|---|
| test cases | 1 to 10 |
| rows and columns | 1 to 8 each |
| colors | `a` through `e` |
| judge limit | 10000 ms, 1536 MB |

Input starts with the case count. Each case gives the row count, the column count, then one line per row, top row first. Output is one integer per case.

Sample input:

```
2
5 5
aaaba
aaaba
aaaba
aaaba
aaaba
5 5
bbbbb
baabb
bbbab
bbbaa
aabab
```

Sample output:

```
2
3
```

## Idea

Think of every reachable grid as a node of a graph and run a best-first search over it. Each tap is an edge, the empty grid is the goal, and the cost of a node is the taps already spent plus a lower bound on the taps still needed. The search pops the node with the smallest predicted total, so the first time it pops the goal the answer is exact.

Four things make the walk affordable.

1. A grid is packed into eight 32-bit words, three bits per cell, one word per column. Copying, comparing and hashing a grid then costs a handful of instructions.
2. Columns never have holes once the blocks settle, so a tap is: clear a row mask in every column the blob touches, then compact each column with a 4096-entry lookup table.
3. A color that is down to one block can never be tapped again, so any tap that would leave such a block is dropped before it enters the queue.
4. A 96-bit fingerprint names a grid, so one visited position takes 16 bytes and two million of them fit inside the 45 MiB processor cache.

The blob search itself is a flood fill on a 64-bit mask. A column is eight bits, so shifting by 1 steps sideways and shifting by 8 steps vertically, and eight rounds settle any blob.

Two more economies ride on top. A table keyed by the dependency shape answers a repeated ordering question with one lookup, and a column-span mask replaces the scan of the columns between the first and last block of a color.

## Why It Works

1. A settled grid has no gaps inside a column, so three bits per cell per column is an exact encoding, not an approximation.
2. A tap removes one edge-connected same-color blob. Gravity inside a column is a lane compaction, and a fully emptied column is dropped, which keeps the grid a plain list of non-empty columns.
3. Reversing the column order maps a grid to a grid with the same answer, and renaming colors in first-appearance order maps it to the same shape. Keeping the smaller of the two mirrored forms and the first-appearance naming means each real position is stored once.
4. A color with one block left is stuck forever, because a tap needs at least two blocks. Such a state is a dead end and never gets queued.
5. A color with two or three blocks left must be cleared by a single tap. Two of them cannot wait for each other, so a dependency cycle among those colors is a proof that the grid is unsolvable, and that branch is cut.
6. A color whose blocks sit in several blobs must grow them together, which needs the colors in between gone first. Ordering those "must go first" facts gives a lower bound: every color takes one tap, and each color that cannot join the ordering takes one more.
7. Best-first search with a lower bound that never overshoots expands every node with a predicted total below the answer, and the first popped goal is optimal.

| term | meaning |
|---|---|
| `BoardState` | eight columns, three bits per cell |
| `compressColumn` | drops deleted cells and closes the gaps |
| `floodComponent` | one connected blob as a 64-bit mask |
| `HashSlot` | 16-byte fingerprint and cost of one settled grid |
| `FrontierNode` | packed grid and hash slot of one queued position |
| `colorSetLowerBound` | admissible estimate of the taps a grid still needs |

A worked trace of the first sample, which is asserted against a brute-force solver. Read the columns bottom up: four columns of five `a` blocks and one column of five `b` blocks. One tap on the `b` column clears all five `b` blocks, that column disappears, and the four `a` columns slide together into a single blob of twenty blocks. The second tap clears the grid, so the answer is 2.

## Code

**Packing.** Two masks describe a column: three bits per cell, and one bit per row byte.

```cpp
static const uint32_t lowLaneMask = 0xFFFu;
static const uint32_t packedColumnMask = 0xFFFFFFu;
```

**Fingerprints.** Three packed words hash to a 64-bit low half and a 32-bit high half, so one slot carries the whole name of a grid with its cost and its generation.

```cpp
struct HashSlot {
  uint64_t sigLow;
  uint32_t sigHigh;
  uint16_t generation;
  uint8_t bestCost;
  uint8_t info;
};
```

The two halves use independent constants, which keeps a pair of distinct grids from sharing a name in any realistic run.

```cpp
static inline void hashPacked96(uint64_t w0, uint64_t w1, uint64_t w2, uint64_t &sigLow, uint32_t &sigHigh) {
  uint64_t a = (w0 * 0x9E3779B97F4A7C15ull) ^ (w1 * 0xC2B2AE3D27D4EB4Full) ^ (w2 * 0x165667B19E3779F9ull);
  a ^= a >> 33;
  a *= 0xFF51AFD7ED558CCDull;
  a ^= a >> 29;
  uint64_t b = (w0 + 0xD6E8FEB86659FD93ull) * 0xA5A35625AA37A7B5ull
             ^ (w1 + 0x9E3779B97F4A7C15ull) * 0xBF58476D1CE4E5B9ull
             ^ (w2 * 0x94D049BB133111EBull);
  b ^= b >> 31;
  sigLow = a;
  sigHigh = uint32_t(b ^ (b >> 32));
}
```

**Column compaction.** A half column is twelve bits, so a 4096-entry table handles four cells at once, and the entry carries its own survivor count in the top bits.

```cpp
static inline uint32_t compressColumn(uint32_t columnWord) {
  uint32_t lowPart = compressTable[columnWord & lowLaneMask];
  uint32_t highPart = compressTable[(columnWord >> 12) & lowLaneMask];
  return (lowPart & lowLaneMask) | ((highPart & lowLaneMask) << (3 * int(lowPart >> 12)));
}
```

The high half climbs by three times the low half's surviving count, and two lookups replace a loop over eight cells.

**Unpacking.** One table entry per half column holds the rows of every color, so a column becomes per-color row masks with two lookups. The canonical naming means the colors in use are exactly `1` to `colorLimit`, so no loop walks unused slots.

```cpp
    uint32_t lowHalf = columnWord & lowLaneMask;
    uint32_t highHalf = (columnWord >> 12) & lowLaneMask;
    uint64_t merged = halfRowMask[lowHalf] | (halfRowMask[highHalf] << 4);
    uint64_t laneBase = uint64_t(columnIndex * 8);
    for (int colorIndex = 1; colorIndex <= colorLimit; ++colorIndex) {
      uint32_t byteMask = uint32_t(merged >> (8 * (colorIndex - 1))) & 0xFFu;
      colorBitboards[colorIndex] |= uint64_t(byteMask) << laneBase;
    }
    colorsInColumn[columnIndex] = uint32_t(columnColorTable[lowHalf]) | uint32_t(columnColorTable[highHalf]);
```

**Blobs.** One color as a 64-bit mask, four shifts per round, and the loop stops as soon as the mask stops growing.

```cpp
static inline uint64_t floodComponent(uint64_t remaining) {
  uint64_t component = remaining & (~remaining + 1ull);
  while (true) {
    uint64_t expanded = component
        | ((component << 1) & 0xFEFEFEFEFEFEFEFEull & remaining)
        | ((component >> 1) & 0x7F7F7F7F7F7F7F7Full & remaining)
        | ((component << 8) & remaining)
        | ((component >> 8) & remaining);
    if (expanded == component) break;
    component = expanded;
  }
  return component;
}
```

**Dependency ordering.** Peel off the colors that nothing blocks; whatever is left holds a cycle.

```cpp
static inline uint32_t cyclicCore(const uint8_t dependencyMask[8], uint32_t presentMask) {
  uint32_t remaining = presentMask;
  while (remaining != 0) {
    uint32_t removable = 0;
    uint32_t candidates = remaining;
    while (candidates != 0) {
      int colorIndex = __builtin_ctz(candidates);
      candidates &= candidates - 1;
      if ((dependencyMask[colorIndex] & remaining) == 0) removable |= 1u << colorIndex;
    }
    if (removable == 0) break;
    remaining &= ~removable;
  }
  return remaining;
}
```

A non-empty remainder means those colors block each other, which is impossible, so the grid is reported as a dead end.

**Column spans.** The columns strictly between the first and last block of a color form one mask, and the colors sitting in them are the ones that color waits for.

```cpp
    uint32_t pres = colPresence[colorIndex];
    uint32_t spanMask = ((1u << (32 - __builtin_clz(pres))) - 1u) & ~(pres - 1u);
    uint32_t gapCols = spanMask & ~pres;
    uint32_t accumulated = 0;
    while (gapCols != 0) {
      int gapColumn = __builtin_ctz(gapCols);
      gapCols &= gapCols - 1;
      accumulated |= colorsInColumn[gapColumn];
    }
```

**Search core.** Every popped grid lists its blobs, drops the hopeless ones, and queues each survivor under its predicted total. A cell with no neighbor can never belong to a removable blob, so the move loop starts from the cells that have one.

```cpp
      uint64_t cells = colorBitboards[colorIndex];
      if (cells == 0) continue;
      uint64_t neighbours = ((cells << 1) & 0xFEFEFEFEFEFEFEFEull) | ((cells >> 1) & 0x7F7F7F7F7F7F7F7Full)
                          | (cells << 8) | (cells >> 8);
      uint64_t remaining = cells & neighbours;
      while (remaining != 0) {
        uint64_t component = floodComponent(remaining);
        remaining &= ~component;
        int groupSize = __builtin_popcountll(component);
        if (groupSize < 2) continue;
        if (colorCounts[colorIndex] - groupSize == 1) continue;
```

`groupSize < 2` rejects a single block, and leaving exactly one block rejects the whole color, because that color could never be tapped again.

```cpp
static inline void pushFrontier(int estimatedCost, int moveCount, const FrontierNode &node) {
  frontierBuckets[estimatedCost][moveCount].push_back(node);
  if (moveCount < 64) {
    liveLow[estimatedCost] |= 1ull << moveCount;
  } else {
    liveHigh[estimatedCost] |= 1ull << (moveCount - 64);
  }
}
```

The bucket keeps the packed grid beside the slot index, so a pop reads its 24 bytes inside the queue entry and can prefetch the next entry before its turn.

## Complexity

Let S be the number of settled grids the search reaches, C the colors (at most 7), and W the columns (at most 8).

| phase | time | space |
|---|---|---|
| pack one case | one pass over the rows | one packed grid |
| unpack a grid | O(W · C) table lookups | one 64-bit mask per color |
| blobs of a grid | one flood fill per blob | one 64-bit mask |
| one tap | O(W) lookups | one packed grid |
| ordering bound | O(C²) plus a few subset checks, then one cached lookup | a 128-entry table of small masks |

| measure | Big O |
|---|---|
| time | O(S · W · C²) |
| space | O(S) 16-byte slots |

Every node costs a constant number of table lookups and bit operations, and the search only expands nodes whose predicted total is below the answer. The dependency bound, the cached ordering answers and the two-or-three-block rule are what keep the expansion count from growing into the millions on a dense 8 by 8 grid.
