# FLING1 — FLING1 (SPOJ)

<https://www.spoj.com/problems/FLING1/>

## Problem

A board holds rows of dots and `B` balls. A move picks one ball and one of four directions. The move is legal when the next cell in that direction is empty and at least one ball sits beyond it. The thrown ball stops in front of the nearest ball and passes the push along. The last ball of the pushed chain leaves the board. Each move removes exactly one ball, so a solved board holds exactly one ball. A board with one ball answers `Yes` and a board with no balls answers `No`.

| item | bound |
|---|---|
| test cases | 1 to 100 |
| rows and columns | 1 to 10 each |
| balls | about one tenth of the cells |
| judge limit | 5000 ms, 1536 MB |

Input starts with the test count. Each case gives `rows columns`, then one line of dots and `B` characters per row. Output is one `Yes` or `No` line per case.

Sample input:

```
4
5 5
.....
.....
..B..
.....
.B..B
5 4
....
B...
B...
....
B...
3 4
BB..
....
.B..
1 1
B
```

Sample output:

```
Yes
Yes
No
Yes
```

## Idea

The board is a small set of occupied cells, so one state is a `BoardMask`. A fling removes the flinger and moves every ball of the ray one step toward the flinger. That shift is the same board as the full chain push, and it costs two mask operations. A depth-first search tries every legal move from a board and stops at the first success. Each move removes one ball, so the search depth is at most the ball count. `rememberBoard` stores every failed board once in a flat open-addressed table. Keys are exact 128-bit masks, so a key match is a real repeat and never a hash collision.

## Why It Works

1. Every move removes one ball, so a search path has at most B - 1 moves and no path revisits a board.
2. The shift view equals the chain view. The flinger lands in front of the first ball, each later ball lands in front of the next one, and the final ball leaves the board, which is the same set of occupied cells.
3. Shifted balls never land on an occupied cell, because each ball lands one step behind the next ball of the ray.
4. Whether a board can be solved depends on that board alone. A board that failed once fails on every path, so the memo table is safe.
5. The table compares full 128-bit keys, so a probe hit is a true repeat of a board.
6. A board with one ball answers `Yes`, a board with no balls answers `No`, and the scan runs while bits remain.

| term | meaning |
|---|---|
| `BoardMask` | 100-bit board, one bit per cell |
| `cellMask` | single-cell mask for each cell |
| `rayMask` | cells strictly beyond the adjacent cell, per cell and direction |
| `adjacentCell` | index of the neighbor cell, or -1 off the board |
| `tableKeys` | flat table of exact 128-bit board keys |
| `tableStamps` | generation stamp per table slot |

A short trace comes from the generator on the first sample case. Rows and columns start at zero.

```
fling ball (4,4) left: ball (4,1) moves to (4,2), board { (2,2), (4,2) }
fling ball (2,2) down: ball (4,2) moves to (3,2), board { (3,2) }
one ball remains, answer Yes
```

The generated answer matches the sample.

## Code

**State and tables.** One mask holds the board. The geometry arrays and the flat hash table are global.

```cpp
using BoardMask = unsigned __int128;

static constexpr int maximumCells = 100;
static constexpr int directionTotal = 4;
static constexpr int initialTableBits = 12;

static int rowTotal = 0;
static int columnTotal = 0;
static BoardMask cellMask[maximumCells];
static BoardMask rayMask[maximumCells][directionTotal];
static int adjacentCell[maximumCells][directionTotal];
static int stepOffset[directionTotal];

static BoardMask *tableKeys = nullptr;
static uint32_t *tableStamps = nullptr;
static size_t tableCapacity = 0;
static size_t tableUsed = 0;
static uint32_t tableStamp = 0;
```

A board uses at most 100 bits, so one 128-bit integer holds every state.

**Hashing and the failed-board memo.** The hash mixes both halves of the mask. A generation stamp replaces a full table clear between cases.

```cpp
static inline uint64_t scrambleBits(uint64_t value) {
  value ^= value >> 30;
  value *= 0xbf58476d1ce4e5b9ULL;
  value ^= value >> 27;
  value *= 0x94d049bb133111ebULL;
  value ^= value >> 31;
  return value;
}

static inline uint64_t boardKeyHash(BoardMask board) {
  uint64_t lowPart = (uint64_t)board;
  uint64_t highPart = (uint64_t)(board >> 64);
  return scrambleBits(lowPart ^ (scrambleBits(highPart) + 0x9e3779b97f4a7c15ULL));
}

static void allocateTable(size_t capacity) {
  tableCapacity = capacity;
  tableKeys = (BoardMask *)calloc(capacity, sizeof(BoardMask));
  tableStamps = (uint32_t *)calloc(capacity, sizeof(uint32_t));
}

static void growTable() {
  size_t oldCapacity = tableCapacity;
  BoardMask *oldKeys = tableKeys;
  uint32_t *oldStamps = tableStamps;
  allocateTable(oldCapacity * 2);
  for (size_t slot = 0; slot < oldCapacity; slot++) {
    if (oldStamps[slot] != tableStamp) {
      continue;
    }
    BoardMask key = oldKeys[slot];
    size_t target = (size_t)boardKeyHash(key) & (tableCapacity - 1);
    while (tableStamps[target] == tableStamp) {
      target = (target + 1) & (tableCapacity - 1);
    }
    tableStamps[target] = tableStamp;
    tableKeys[target] = key;
  }
  free(oldKeys);
  free(oldStamps);
}

static bool rememberBoard(BoardMask board) {
  if (tableUsed * 10 >= tableCapacity * 6) {
    growTable();
  }
  size_t slot = (size_t)boardKeyHash(board) & (tableCapacity - 1);
  while (tableStamps[slot] == tableStamp) {
    if (tableKeys[slot] == board) {
      return false;
    }
    slot = (slot + 1) & (tableCapacity - 1);
  }
  tableStamps[slot] = tableStamp;
  tableKeys[slot] = board;
  tableUsed += 1;
  return true;
}
```

`rememberBoard` returns false on a repeat, which stops that branch.

**Geometry and the shift.** `prepareGeometry` fills the neighbor and ray tables for the current case. `shiftRayTowardFlinger` moves a ray one step toward the flinger.

```cpp
static inline int lowestCell(BoardMask board) {
  uint64_t lowPart = (uint64_t)board;
  if (lowPart != 0) {
    return __builtin_ctzll(lowPart);
  }
  return 64 + __builtin_ctzll((uint64_t)(board >> 64));
}

static void prepareGeometry() {
  int rowDelta[directionTotal] = {-1, 0, 0, 1};
  int columnDelta[directionTotal] = {0, -1, 1, 0};
  for (int direction = 0; direction < directionTotal; direction++) {
    stepOffset[direction] = rowDelta[direction] * columnTotal + columnDelta[direction];
  }
  int totalCells = rowTotal * columnTotal;
  for (int cell = 0; cell < totalCells; cell++) {
    cellMask[cell] = ((BoardMask)1) << cell;
    int row = cell / columnTotal;
    int column = cell % columnTotal;
    for (int direction = 0; direction < directionTotal; direction++) {
      int nextRow = row + rowDelta[direction];
      int nextColumn = column + columnDelta[direction];
      if (nextRow < 0 || nextRow >= rowTotal || nextColumn < 0 || nextColumn >= columnTotal) {
        adjacentCell[cell][direction] = -1;
        rayMask[cell][direction] = 0;
        continue;
      }
      adjacentCell[cell][direction] = nextRow * columnTotal + nextColumn;
      BoardMask ray = 0;
      int scanRow = row + 2 * rowDelta[direction];
      int scanColumn = column + 2 * columnDelta[direction];
      while (scanRow >= 0 && scanRow < rowTotal && scanColumn >= 0 && scanColumn < columnTotal) {
        ray |= ((BoardMask)1) << (scanRow * columnTotal + scanColumn);
        scanRow += rowDelta[direction];
        scanColumn += columnDelta[direction];
      }
      rayMask[cell][direction] = ray;
    }
  }
}

static inline BoardMask shiftRayTowardFlinger(BoardMask ray, int direction) {
  int offset = stepOffset[direction];
  if (offset > 0) {
    return ray >> offset;
  }
  return ray << (-offset);
}
```

The ray starts two cells away, so the gap rule is part of the mask.

**Search.** `searchBoard` walks the set bits of the board and tries four directions per ball.

```cpp
static bool searchBoard(BoardMask board, int ballCount) {
  if (ballCount == 1) {
    return true;
  }
  if (ballCount == 0) {
    return false;
  }
  if (!rememberBoard(board)) {
    return false;
  }
  BoardMask remaining = board;
  while (remaining != 0) {
    int cell = lowestCell(remaining);
    remaining &= remaining - 1;
    for (int direction = 0; direction < directionTotal; direction++) {
      int neighbor = adjacentCell[cell][direction];
      if (neighbor < 0) {
        continue;
      }
      if ((board & cellMask[neighbor]) != 0) {
        continue;
      }
      BoardMask ray = board & rayMask[cell][direction];
      if (ray == 0) {
        continue;
      }
      BoardMask nextBoard = (board & ~cellMask[cell] & ~ray) |
                            shiftRayTowardFlinger(ray, direction);
      if (searchBoard(nextBoard, ballCount - 1)) {
        return true;
      }
    }
  }
  return false;
}
```

The two mask operations `(board & ~cellMask[cell] & ~ray)` and `shiftRayTowardFlinger(ray, direction)` build the next board in constant time.

**Reader.** The reader loads all of stdin once, then scans integers and cell characters while it skips whitespace.

```cpp
static char *inputData = nullptr;
static size_t inputLength = 0;
static size_t inputPosition = 0;

static void readAllInput() {
  size_t capacity = 1 << 16;
  inputData = (char *)malloc(capacity);
  while (true) {
    if (inputLength == capacity) {
      capacity *= 2;
      inputData = (char *)realloc(inputData, capacity);
    }
    size_t received = fread(inputData + inputLength, 1, capacity - inputLength, stdin);
    if (received == 0) {
      break;
    }
    inputLength += received;
  }
  inputData[inputLength] = '\0';
}

static inline bool isSpaceCharacter(char symbol) {
  return symbol == ' ' || symbol == '\n' || symbol == '\r' ||
         symbol == '\t' || symbol == '\v' || symbol == '\f';
}

static void skipSpaces() {
  while (inputPosition < inputLength && isSpaceCharacter(inputData[inputPosition])) {
    inputPosition += 1;
  }
}

static int readInteger() {
  skipSpaces();
  int value = 0;
  while (inputPosition < inputLength &&
         inputData[inputPosition] >= '0' && inputData[inputPosition] <= '9') {
    value = value * 10 + (inputData[inputPosition] - '0');
    inputPosition += 1;
  }
  return value;
}

static char readCellCharacter() {
  skipSpaces();
  if (inputPosition >= inputLength) {
    return '.';
  }
  char symbol = inputData[inputPosition];
  inputPosition += 1;
  return symbol;
}
```

Skipping whitespace covers spaces, tabs, CRLF line endings and blank lines.

**Driver.** `main` runs each case, resets the table stamp, and appends one answer to a byte buffer.

```cpp
int main() {
  readAllInput();
  allocateTable((size_t)1 << initialTableBits);
  static char outputData[1 << 16];
  size_t outputLength = 0;
  int testTotal = readInteger();
  for (int testIndex = 0; testIndex < testTotal; testIndex++) {
    rowTotal = readInteger();
    columnTotal = readInteger();
    if (rowTotal < 0) {
      rowTotal = 0;
    }
    if (columnTotal < 0) {
      columnTotal = 0;
    }
    if (rowTotal > 0 && columnTotal > 0) {
      prepareGeometry();
    }
    int totalCells = rowTotal * columnTotal;
    BoardMask board = 0;
    int ballCount = 0;
    for (int cell = 0; cell < totalCells; cell++) {
      char symbol = readCellCharacter();
      if (symbol == 'B') {
        board |= ((BoardMask)1) << cell;
        ballCount += 1;
      }
    }
    tableUsed = 0;
    tableStamp += 1;
    bool solved = searchBoard(board, ballCount);
    if (outputLength + 5 > sizeof(outputData)) {
      fwrite(outputData, 1, outputLength, stdout);
      outputLength = 0;
    }
    if (solved) {
      outputData[outputLength] = 'Y';
      outputData[outputLength + 1] = 'e';
      outputData[outputLength + 2] = 's';
      outputData[outputLength + 3] = '\n';
      outputLength += 4;
    } else {
      outputData[outputLength] = 'N';
      outputData[outputLength + 1] = 'o';
      outputData[outputLength + 2] = '\n';
      outputLength += 3;
    }
  }
  if (outputLength > 0) {
    fwrite(outputData, 1, outputLength, stdout);
  }
  return 0;
}
```

The answer buffer flushes when it fills, so output costs one write per block.

## Complexity

| phase | time | space |
|---|---|---|
| board encode | O(cells) per case | one 128-bit mask |
| geometry build | O(cells * 4) per case | four tables of 100 entries |
| search | O(S * B * 4) | O(S) keys, 16 bytes each |
| output | O(cases) | one 64 KiB buffer |

| measure | Big O |
|---|---|
| time per case | O(S * B * 4) |
| space per case | O(S) board keys |
| hash probe | O(1) expected |
| single move | O(B) bits scanned |

S is the number of boards reachable from the start board and B is the ball count. The statement keeps B near one tenth of the cells, and the memo table shares one entry per reachable board.
