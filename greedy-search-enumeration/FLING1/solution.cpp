#pragma GCC optimize("O3")

#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>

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
