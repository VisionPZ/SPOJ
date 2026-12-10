# MMAHWIRE — Manhattan Wire (SPOJ)

<https://www.spoj.com/problems/MMAHWIRE/>

## Problem

Draw two wires through a grid, one joining the two cells marked 2 and one joining the two cells marked 3. A wire steps between side-adjacent cells that are not blocked, and the two wires may not share a cell. Report the smallest total number of cell borders crossed, or 0 when no pair of wires exists.

Each dataset starts with the row count `height` and the column count `width`. The next `height` rows hold `width` digits: 0 is empty, 1 is an obstacle, and 2 and 3 mark the wire ends. A line holding two zeros ends the input. Print one total per dataset.

| item | bound |
|---|---|
| rows `height` | 2 to 9 |
| columns `width` | 2 to 9 |
| datasets | until the two-zero line |
| judge limit | 100 ms, 1536 MB |

The tiny board drives the design: a frontier state fits in one machine word.

Sample input:

```
5 5
0 0 0 0 0
0 0 0 3 0
2 0 2 0 0
1 0 1 1 1
0 0 0 0 3
2 3
2 2 0
0 3 3
6 5
2 0 0 0 0
0 3 0 0 0
0 0 0 0 0
1 1 1 0 0
0 0 0 0 0
0 0 2 3 0
0 0
```

Sample output:

```
18
2
17
```

## Idea

Sweep the board like a comb pulled across a row: only the loose wire ends at the comb's teeth matter, not the cells behind them. This is a frontier dynamic program, also called a plug DP. Each cell is visited once, and the state records how the partial wires cross the cut between processed and unprocessed cells.

Each frontier slot holds one of four things: empty, one end of an unfinished uncolored segment, the matching other end, or a segment end already tied to one of the two terminals. An uncolored segment has exactly two ends, so one slot stores the distance to its partner and the partner stores the negative direction. A terminal end carries its wire color. At each cell the program tries each legal local pattern: unused, pass straight, turn, join two ends, start a new segment, or stop at a terminal. Each new edge adds one to the cost.

Making the partner distance explicit is the speed trick. The older version stored pair labels and renumbered them after each move. Now a move rewrites two slots, so the inner loop avoids a ten-slot canonicalization pass. The number of frontier states stays bounded by the non-crossing pairings of ten slots, a few thousand shapes on a nine-wide board.

Enumerating one wire path instead is exponential, because a wide-open board has astronomically many simple paths.

Takeaway: name each end's partner directly, and each cell transition becomes a constant-time edit.

## Why It Works

1. The processed cells form a prefix in row-major order, so each wire edge between processed and unprocessed cells crosses the frontier exactly once.
2. A segment with no terminal has two frontier ends; a segment with one terminal has one; a segment with both terminals is complete and leaves the frontier.
3. Two wires in the plane cannot cross, so the frontier pairing is non-crossing.
4. A code from 1 to 9 at slot i points to its partner at slot i+code; a code from 17 to 25 points to slot i-(code-16). The partner is stored, not inferred.
5. The local transition list covers each legal cell degree: 0 or 2 for an empty cell and 1 for a terminal.
6. Joining the two ends of the same pair would close a loop with no terminal, so that move is skipped.
7. A greedy feasible pair gives an upper bound, so a state whose cost already exceeds that bound cannot lead to a better total.
8. The final all-empty state means both wires are complete, and its cost is the total border count.

| term | meaning |
|---|---|
| `state` | packed frontier slots, five bits each |
| `left` | plug entering the current cell from the left |
| `up` | plug entering the current cell from above |
| `kOpenLimit` | largest slot distance, nine on a nine-wide board |
| `kCloseBase` | first code of a closing end |
| `kUnmatchedTwo`, `kUnmatchedThree` | ends already attached to a terminal |
| `upperBound` | cost of a greedy feasible pair, used only for pruning |

The table names the values that move through the frontier.

A script trace of the second sample dataset, a 2 by 3 board with the rows 2 2 0 and 0 3 3, shows the state count at each cell:

```
cell r0c0 kind=2: 2 states, min cost 1
cell r0c1 kind=2: 3 states, min cost 1
cell r0c2 kind=0: 2 states, min cost 1
cell r1c0 kind=0: 1 states, min cost 1
cell r1c1 kind=3: 1 states, min cost 2
cell r1c2 kind=3: 1 states, min cost 2
answer 2
```

The first wire takes the horizontal border between the two 2 cells, the second takes the border between the two 3 cells, and the final state costs 2, matching the sample.

## Code

The program packs the frontier into one 64-bit word, keeps a small open-addressing table of cheapest cost per state, and rewrites two slots per move.

**Frontier word and state table.** Five bits hold one slot, so ten slots fit in fifty bits. A state is stored as `state + 1`, which leaves zero as the empty marker, and the cost rides in the top bits of the same word.

```cpp
constexpr int kMaxCells = 81;
constexpr int kSlotBits = 5;
constexpr uint64_t kSlotMask = 31;
constexpr int kOpenLimit = 9;
constexpr int kCloseBase = 16;
constexpr int kUnmatchedTwo = 11;
constexpr int kUnmatchedThree = 12;
constexpr int kUnreachableCost = 1000000000;
constexpr int kHashBits = 13;
constexpr int kHashSize = 1 << kHashBits;
constexpr uint64_t kPayloadMask = (1ULL << 50) - 1;
constexpr int kCostShift = 50;
constexpr int kFlushBytes = 1 << 17;

struct StateTable {
  uint64_t keys[kHashSize];
  int used[kHashSize];
  int usedCount;
};

StateTable tables[2];

inline uint64_t mixState(uint64_t value) {
  return (value + 0x9e3779b97f4a7c15ULL) * 0xbf58476d1ce4e5b9ULL;
}
```

`relax` inserts a state or lowers its cost, and `clearTable` walks the used slots and zeroes them, which keeps the table small enough to stay in cache.

```cpp
inline void relax(StateTable& table, uint64_t state, int cost) {
  uint64_t key = state + 1;
  int slot = int(mixState(state) >> (64 - kHashBits));
  for (;;) {
    uint64_t entry = table.keys[slot];
    if (entry == 0) {
      table.keys[slot] = key | (uint64_t(cost) << kCostShift);
      table.used[table.usedCount++] = slot;
      return;
    }
    if ((entry & kPayloadMask) == key) {
      if (cost < int(entry >> kCostShift)) {
        table.keys[slot] = key | (uint64_t(cost) << kCostShift);
      }
      return;
    }
    slot = (slot + 1) & (kHashSize - 1);
  }
}

inline void clearTable(StateTable& table) {
  for (int index = 0; index < table.usedCount; ++index) {
    table.keys[table.used[index]] = 0;
  }
  table.usedCount = 0;
}
```

**Slot helpers.** Read, write, classify, find the partner, and link two ends. An opening end stores the distance to its partner, a closing end stores the same distance with the `kCloseBase` offset, and `pairPartner` returns the other slot in constant time.

```cpp
inline int getSlot(uint64_t state, int index) {
  return int((state >> (index * kSlotBits)) & kSlotMask);
}

inline uint64_t setSlot(uint64_t state, int index, int code) {
  uint64_t shift = uint64_t(index * kSlotBits);
  return (state & ~(kSlotMask << shift)) | (uint64_t(code) << shift);
}

inline bool isPairCode(int code) {
  return (code >= 1 && code <= kOpenLimit) ||
         (code >= kCloseBase + 1 && code <= kCloseBase + kOpenLimit);
}

inline int pairPartner(int position, int code) {
  if (code <= kOpenLimit) return position + code;
  return position - (code - kCloseBase);
}

inline uint64_t linkPair(uint64_t state, int first, int second) {
  int low = first < second ? first : second;
  int high = first < second ? second : first;
  uint64_t result = setSlot(state, low, high - low);
  return setSlot(result, high, kCloseBase + (high - low));
}
```

**Greedy upper bound.** A breadth-first search for each wire, in both orders, gives a feasible total. The first search blocks the other wire's terminals; after it finishes, its cells join the blocked set for the second search. The smaller of the two orders is a valid upper bound for pruning.

```cpp
int greedyBound(int height, int width, const int* twoCells, const int* threeCells) {
  int best = kUnreachableCost;
  for (int order = 0; order < 2; ++order) {
    bool blocked[kMaxCells];
    int cellCount = height * width;
    for (int index = 0; index < cellCount; ++index) blocked[index] = kinds[index] == 1;
    const int* firstStart = order == 0 ? twoCells : threeCells;
    const int* secondStart = order == 0 ? threeCells : twoCells;
    const int* firstForbidden = order == 0 ? threeCells : twoCells;
    const int* secondForbidden = order == 0 ? twoCells : threeCells;
    blocked[firstForbidden[0]] = true;
    blocked[firstForbidden[1]] = true;
    int pathCells[kMaxCells];
    int pathLength = 0;
    int firstLength = shortestPath(height, width, blocked, firstStart[0], firstStart[1], pathCells, pathLength);
    if (firstLength < 0) continue;
    for (int index = 0; index < cellCount; ++index) blocked[index] = kinds[index] == 1;
    for (int index = 0; index < pathLength; ++index) blocked[pathCells[index]] = true;
    blocked[secondForbidden[0]] = true;
    blocked[secondForbidden[1]] = true;
    int secondLength = shortestPath(height, width, blocked, secondStart[0], secondStart[1], pathCells, pathLength);
    if (secondLength < 0) continue;
    int total = firstLength + secondLength;
    if (total < best) best = total;
  }
  return best;
}
```

**Early rejection.** `boundaryAlternates` lists the terminals around the outer border. When the two colors alternate, the wires must cross, so the answer is 0.

```cpp
bool boundaryAlternates(int height, int width) {
  int order[4];
  int count = 0;
  for (int column = 0; column < width; ++column) {
    int kind = kinds[column];
    if (kind == 2 || kind == 3) {
      if (count < 4) order[count] = kind;
      ++count;
    }
  }
  for (int row = 1; row < height; ++row) {
    int kind = kinds[row * width + width - 1];
    if (kind == 2 || kind == 3) {
      if (count < 4) order[count] = kind;
      ++count;
    }
  }
  for (int column = width - 2; column >= 0; --column) {
    int kind = kinds[(height - 1) * width + column];
    if (kind == 2 || kind == 3) {
      if (count < 4) order[count] = kind;
      ++count;
    }
  }
  for (int row = height - 2; row >= 1; --row) {
    int kind = kinds[row * width];
    if (kind == 2 || kind == 3) {
      if (count < 4) order[count] = kind;
      ++count;
    }
  }
  if (count != 4) return false;
  return order[0] == order[2] && order[1] == order[3] && order[0] != order[1];
}
```

`colorReaches` checks that each color still has a path when the other color's terminals are blocked; a failed check also answers 0.

**Cell transitions.** The sweep walks the cells in row-major order. It decodes the two incoming plugs `left` and `up`, adds a Manhattan estimate to the target cost, prunes states that cannot beat `best`, and then applies the local pattern list.

```cpp
      int cellIndex = row * width + column;
      int cellKind = kinds[cellIndex];
      bool rightOk = column + 1 < width;
      bool downOk = row + 1 < height;
      int headOfSlot[kMaxCells];
      for (int slot = 0; slot <= width; ++slot) {
        headOfSlot[slot] = slot < column ? (row + 1) * width + slot
                                         : row * width + (slot == width ? column : slot);
      }
      bool twoStarted = twoCells[0] < cellIndex || twoCells[1] < cellIndex;
      bool threeStarted = threeCells[0] < cellIndex || threeCells[1] < cellIndex;
      const int* distanceTwo = terminalDistance[twoCells[0] >= cellIndex ? 0 : 1];
      const int* distanceThree = terminalDistance[threeCells[0] >= cellIndex ? 2 : 3];
      int idleTwo = twoStarted ? 0 : terminalDistance[1][twoCells[0]];
      int idleThree = threeStarted ? 0 : terminalDistance[3][threeCells[0]];
      clearTable(*following);
      int count = current->usedCount;
      for (int index = 0; index < count; ++index) {
        uint64_t entry = current->keys[current->used[index]];
        uint64_t state = (entry & kPayloadMask) - 1;
        int cost = int(entry >> kCostShift);
        int left = 0;
        int up = 0;
        int estimate = 0;
        bool hasPair = false;
        int twoHead = 0;
        int twoSecondHead = 0;
        int twoHeadCount = 0;
        int threeHead = 0;
        int threeSecondHead = 0;
        int threeHeadCount = 0;
        for (int slot = 0; slot <= width; ++slot) {
          int code = int((state >> (slot * kSlotBits)) & kSlotMask);
          if (code == 0) continue;
          if (slot == width) left = code;
          if (slot == column) up = code;
          if (code == kUnmatchedTwo) {
            if (twoHeadCount == 0) twoHead = headOfSlot[slot];
            else twoSecondHead = headOfSlot[slot];
            ++twoHeadCount;
          } else if (code == kUnmatchedThree) {
            if (threeHeadCount == 0) threeHead = headOfSlot[slot];
            else threeSecondHead = headOfSlot[slot];
            ++threeHeadCount;
          } else {
            hasPair = true;
          }
        }
        if (twoHeadCount == 1) {
          estimate += distanceTwo[twoHead];
        } else if (twoHeadCount >= 2) {
          int dr = rowOf[twoHead] - rowOf[twoSecondHead];
          int dc = columnOf[twoHead] - columnOf[twoSecondHead];
          estimate += (dr < 0 ? -dr : dr) + (dc < 0 ? -dc : dc);
        }
        if (threeHeadCount == 1) {
          estimate += distanceThree[threeHead];
        } else if (threeHeadCount >= 2) {
          int dr = rowOf[threeHead] - rowOf[threeSecondHead];
          int dc = columnOf[threeHead] - columnOf[threeSecondHead];
          estimate += (dr < 0 ? -dr : dr) + (dc < 0 ? -dc : dc);
        }
        if (!hasPair) estimate += idleTwo + idleThree;
        if (cost + estimate >= best) continue;
        if (cellKind == 1) {
          if (left == 0 && up == 0) relax(*following, state, cost);
        } else if (cellKind == 2 || cellKind == 3) {
          int color = cellKind == 2 ? kUnmatchedTwo : kUnmatchedThree;
          if (left != 0 && up != 0) continue;
          if (left != 0 || up != 0) {
            int code = left != 0 ? left : up;
            int position = left != 0 ? width : column;
            uint64_t cleared = setSlot(state, position, 0);
            if (isPairCode(code)) {
              int other = pairPartner(position, code);
              relax(*following, setSlot(cleared, other, color), cost);
            } else if (code == color) {
              relax(*following, cleared, cost);
            }
          } else {
            if (rightOk && cost + 1 < best) relax(*following, setSlot(state, width, color), cost + 1);
            if (downOk && cost + 1 < best) relax(*following, setSlot(state, column, color), cost + 1);
          }
        } else if (left == 0 && up == 0) {
          relax(*following, state, cost);
          if (rightOk && downOk && cost + 2 < best) {
            relax(*following, linkPair(state, width, column), cost + 2);
          }
        } else if (left != 0 && up != 0) {
          uint64_t cleared = setSlot(setSlot(state, width, 0), column, 0);
          bool leftIsPair = isPairCode(left);
          bool upIsPair = isPairCode(up);
          if (leftIsPair && upIsPair) {
            int leftPartner = pairPartner(width, left);
            int upPartner = pairPartner(column, up);
            if (leftPartner == column) continue;
            relax(*following, linkPair(cleared, leftPartner, upPartner), cost);
          } else if (leftIsPair) {
            if (up != kUnmatchedTwo && up != kUnmatchedThree) continue;
            relax(*following, setSlot(cleared, pairPartner(width, left), up), cost);
          } else if (upIsPair) {
            if (left != kUnmatchedTwo && left != kUnmatchedThree) continue;
            relax(*following, setSlot(cleared, pairPartner(column, up), left), cost);
          } else if (left == up) {
            relax(*following, cleared, cost);
          }
        } else {
          int code = left != 0 ? left : up;
          int position = left != 0 ? width : column;
          uint64_t cleared = setSlot(state, position, 0);
          if (isPairCode(code)) {
            int other = pairPartner(position, code);
            if (rightOk && cost + 1 < best) relax(*following, linkPair(cleared, other, width), cost + 1);
            if (downOk && cost + 1 < best) relax(*following, linkPair(cleared, other, column), cost + 1);
          } else {
            if (rightOk && cost + 1 < best) relax(*following, setSlot(cleared, width, code), cost + 1);
            if (downOk && cost + 1 < best) relax(*following, setSlot(cleared, column, code), cost + 1);
          }
        }
      }
```

An obstacle needs empty incoming plugs. A terminal keeps one incident edge and carries its color. An empty cell with two incoming plugs joins their segments, an empty cell with none may start a new pair, and joining the two ends of one pair is skipped because it would close a loop with no terminal. The final check looks for the state word zero, stored as key one.

**Driver.** The reader loads one dataset, locates the four terminals, transposes tall boards to keep the frontier narrow, and writes one total.

```cpp
int main() {
  readAllInput();
  for (;;) {
    int height = nextInt();
    int width = nextInt();
    if (height == 0 && width == 0) break;
    if (height <= 0 || width <= 0) break;
    int cellCount = height * width;
    for (int index = 0; index < cellCount; ++index) kinds[index] = nextInt();
    int twoCells[2];
    int threeCells[2];
    int twoCount = 0, threeCount = 0;
    for (int index = 0; index < cellCount; ++index) {
      if (kinds[index] == 2) {
        if (twoCount < 2) twoCells[twoCount] = index;
        ++twoCount;
      } else if (kinds[index] == 3) {
        if (threeCount < 2) threeCells[threeCount] = index;
        ++threeCount;
      }
    }
    int answer = 0;
    if (twoCount == 2 && threeCount == 2) {
      if (height < width) {
        int transposed[kMaxCells];
        for (int row = 0; row < height; ++row) {
          for (int column = 0; column < width; ++column) {
            transposed[column * height + row] = kinds[row * width + column];
          }
        }
        for (int index = 0; index < cellCount; ++index) kinds[index] = transposed[index];
        int rebuiltTwo[2], rebuiltThree[2];
        for (int index = 0; index < 2; ++index) {
          int row = twoCells[index] / width;
          int column = twoCells[index] - row * width;
          rebuiltTwo[index] = column * height + row;
          row = threeCells[index] / width;
          column = threeCells[index] - row * width;
          rebuiltThree[index] = column * height + row;
        }
        twoCells[0] = rebuiltTwo[0]; twoCells[1] = rebuiltTwo[1];
        threeCells[0] = rebuiltThree[0]; threeCells[1] = rebuiltThree[1];
        int savedWidth = width;
        width = height;
        height = savedWidth;
      }
      answer = solveGrid(height, width, twoCells, threeCells);
    }
    appendInt(answer);
  }
  if (outputLength > 0) fwrite(outputBuffer, 1, outputLength, stdout);
  return 0;
}
```

The terminal scan rejects a board without exactly two cells of each color; those boards print 0. The output buffer flushes in large blocks.

## Complexity

Let S be the number of frontier states, W the board width, and P the number of datasets.

| phase | time | space |
|---|---|---|
| early checks | O(H + W) border scan, O(H W) per color | O(H W) |
| greedy bound | O(H W) per order | O(H W) |
| frontier DP | O(H W S) constant-time transitions | O(S + H W) |
| output | one line per dataset | output buffer |

The table shows one pass over the board and a small state map.

| measure | Big O |
|---|---|
| time per dataset | O(H W S) |
| time for P datasets | O(P H W S) |
| space | O(S + H W) |

For a nine-wide board S stays in the low thousands, so a solvable dataset runs in a few milliseconds. The border scan and the two reachability searches cost one small pass, and a crossed board answers before the sweep starts. Enumerating first paths instead is exponential and stalls on boards with no disjoint pair.
