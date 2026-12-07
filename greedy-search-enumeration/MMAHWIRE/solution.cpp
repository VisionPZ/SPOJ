#pragma GCC optimize("O3")
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <algorithm>

namespace {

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

char* inputData = nullptr;
size_t inputLength = 0;
size_t inputCapacity = 0;
size_t scanPos = 0;

void readAllInput() {
  inputCapacity = 1 << 20;
  inputData = static_cast<char*>(malloc(inputCapacity));
  for (;;) {
    if (inputLength == inputCapacity) {
      inputCapacity *= 2;
      inputData = static_cast<char*>(realloc(inputData, inputCapacity));
    }
    size_t got = fread(inputData + inputLength, 1, inputCapacity - inputLength, stdin);
    if (got == 0) break;
    inputLength += got;
  }
}

inline int nextInt() {
  while (scanPos < inputLength &&
         (inputData[scanPos] < '0' || inputData[scanPos] > '9')) {
    ++scanPos;
  }
  int value = 0;
  while (scanPos < inputLength &&
         inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
    value = value * 10 + (inputData[scanPos] - '0');
    ++scanPos;
  }
  return value;
}

int kinds[kMaxCells];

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

bool colorReaches(int height, int width, int startCell, int targetCell,
                  const int* forbidden) {
  bool seen[kMaxCells];
  int queue[kMaxCells];
  memset(seen, 0, sizeof(seen));
  seen[forbidden[0]] = true;
  seen[forbidden[1]] = true;
  int head = 0, tail = 0;
  queue[tail++] = startCell;
  seen[startCell] = true;
  while (head < tail) {
    int cell = queue[head++];
    if (cell == targetCell) return true;
    int row = cell / width;
    int column = cell - row * width;
    if (row > 0) {
      int nextCell = cell - width;
      if (!seen[nextCell] && kinds[nextCell] != 1) {
        seen[nextCell] = true;
        queue[tail++] = nextCell;
      }
    }
    if (row + 1 < height) {
      int nextCell = cell + width;
      if (!seen[nextCell] && kinds[nextCell] != 1) {
        seen[nextCell] = true;
        queue[tail++] = nextCell;
      }
    }
    if (column > 0) {
      int nextCell = cell - 1;
      if (!seen[nextCell] && kinds[nextCell] != 1) {
        seen[nextCell] = true;
        queue[tail++] = nextCell;
      }
    }
    if (column + 1 < width) {
      int nextCell = cell + 1;
      if (!seen[nextCell] && kinds[nextCell] != 1) {
        seen[nextCell] = true;
        queue[tail++] = nextCell;
      }
    }
  }
  return false;
}

int shortestPath(int height, int width, bool* blocked, int startCell,
                 int targetCell, int* pathCells, int& pathLength) {
  if (blocked[startCell] || blocked[targetCell]) return -1;
  int distance[kMaxCells];
  int parent[kMaxCells];
  int queue[kMaxCells];
  int cellCount = height * width;
  for (int index = 0; index < cellCount; ++index) {
    distance[index] = -1;
    parent[index] = -1;
  }
  int head = 0, tail = 0;
  queue[tail++] = startCell;
  distance[startCell] = 0;
  while (head < tail) {
    int cell = queue[head++];
    if (cell == targetCell) break;
    int row = cell / width;
    int column = cell - row * width;
    if (row > 0) {
      int nextCell = cell - width;
      if (!blocked[nextCell] && kinds[nextCell] != 1 && distance[nextCell] < 0) {
        distance[nextCell] = distance[cell] + 1;
        parent[nextCell] = cell;
        queue[tail++] = nextCell;
      }
    }
    if (row + 1 < height) {
      int nextCell = cell + width;
      if (!blocked[nextCell] && kinds[nextCell] != 1 && distance[nextCell] < 0) {
        distance[nextCell] = distance[cell] + 1;
        parent[nextCell] = cell;
        queue[tail++] = nextCell;
      }
    }
    if (column > 0) {
      int nextCell = cell - 1;
      if (!blocked[nextCell] && kinds[nextCell] != 1 && distance[nextCell] < 0) {
        distance[nextCell] = distance[cell] + 1;
        parent[nextCell] = cell;
        queue[tail++] = nextCell;
      }
    }
    if (column + 1 < width) {
      int nextCell = cell + 1;
      if (!blocked[nextCell] && kinds[nextCell] != 1 && distance[nextCell] < 0) {
        distance[nextCell] = distance[cell] + 1;
        parent[nextCell] = cell;
        queue[tail++] = nextCell;
      }
    }
  }
  if (distance[targetCell] < 0) return -1;
  pathLength = 0;
  int current = targetCell;
  while (current != -1) {
    pathCells[pathLength++] = current;
    current = parent[current];
  }
  return distance[targetCell];
}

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

inline int manhattan(int first, int second, int width) {
  int firstRow = first / width, firstColumn = first - firstRow * width;
  int secondRow = second / width, secondColumn = second - secondRow * width;
  int dr = firstRow - secondRow;
  int dc = firstColumn - secondColumn;
  if (dr < 0) dr = -dr;
  if (dc < 0) dc = -dc;
  return dr + dc;
}

int rowOf[kMaxCells];
int columnOf[kMaxCells];
int terminalDistance[4][kMaxCells];

int solveGrid(int height, int width, const int* twoCells, const int* threeCells) {
  if (boundaryAlternates(height, width)) return 0;
  if (!colorReaches(height, width, twoCells[0], twoCells[1], threeCells)) return 0;
  if (!colorReaches(height, width, threeCells[0], threeCells[1], twoCells)) return 0;
  int upperBound = greedyBound(height, width, twoCells, threeCells);
  for (int cell = 0; cell < height * width; ++cell) {
    int row = cell / width;
    rowOf[cell] = row;
    columnOf[cell] = cell - row * width;
  }
  const int terminalCells[4] = {twoCells[0], twoCells[1], threeCells[0], threeCells[1]};
  for (int terminal = 0; terminal < 4; ++terminal) {
    int terminalCell = terminalCells[terminal];
    int terminalRow = rowOf[terminalCell];
    int terminalColumn = columnOf[terminalCell];
    for (int cell = 0; cell < height * width; ++cell) {
      int dr = rowOf[cell] - terminalRow;
      int dc = columnOf[cell] - terminalColumn;
      terminalDistance[terminal][cell] = (dr < 0 ? -dr : dr) + (dc < 0 ? -dc : dc);
    }
  }
  int lowerBound = terminalDistance[1][twoCells[0]] + terminalDistance[3][threeCells[0]];
  if (lowerBound >= upperBound) return upperBound;

  StateTable* current = &tables[0];
  StateTable* following = &tables[1];
  clearTable(*current);
  clearTable(*following);
  relax(*current, 0, 0);
  int best = upperBound;
  bool haveBound = upperBound < kUnreachableCost;
  for (int row = 0; row < height; ++row) {
    for (int column = 0; column < width; ++column) {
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
      std::swap(current, following);
      if (current->usedCount == 0) return haveBound ? best : 0;
    }
  }
  for (int index = 0; index < current->usedCount; ++index) {
    uint64_t entry = current->keys[current->used[index]];
    if ((entry & kPayloadMask) == 1) {
      int cost = int(entry >> kCostShift);
      if (cost < best) best = cost;
    }
  }
  return haveBound ? best : 0;
}

char outputBuffer[kFlushBytes + 64];
int outputLength = 0;

void appendInt(int value) {
  char digits[16];
  int length = 0;
  if (value == 0) {
    digits[length++] = '0';
  } else {
    while (value > 0) {
      digits[length++] = char('0' + value % 10);
      value /= 10;
    }
  }
  for (int index = length - 1; index >= 0; --index) {
    outputBuffer[outputLength++] = digits[index];
  }
  outputBuffer[outputLength++] = '\n';
  if (outputLength >= kFlushBytes) {
    fwrite(outputBuffer, 1, outputLength, stdout);
    outputLength = 0;
  }
}

}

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
