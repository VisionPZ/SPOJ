#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <queue>
#include <string>

using namespace std;

static constexpr int maxCells = 100;
static constexpr int maxSlots = 400;
static constexpr int hashMask = 65535;
static constexpr int astarNodeCap = 40000;
static constexpr int historyCap = 131072;
static constexpr int flushBlockBytes = 262144;
static constexpr int maxCases = 205;
static constexpr int hashResetLoad = 45000;
static constexpr int missingCost = 1 << 20;
static constexpr int blankGoalSentinel = 99;
static constexpr int inputBufferBytes = 1 << 20;

static const int dirRow[4] = {-1, 1, 0, 0};
static const int dirCol[4] = {0, 0, -1, 1};
static const int inverseDir[5] = {1, 0, 3, 2, 9};
static const char moveLetters[4] = {'U', 'D', 'L', 'R'};

struct alignas(16) BeamState {
  uint8_t board[maxCells];
  uint8_t prevDir;
  int16_t manhattan;
  int rawScore;
  int historyIndex;
  uint64_t hashKey;
};

struct AStarNode {
  int priority;
  int steps;
  int manhattan;
  int linearConflict;
  int nodeId;
  uint8_t holeCell;
  uint64_t hashKey;

  bool operator>(const AStarNode& other) const {
    return priority > other.priority;
  }
};

static char inputBuffer[inputBufferBytes];
static size_t inputLength;
static size_t scanPos;
static string outputBuffer;

static int boardSide;
static int cellCount;
static int potentialTable[20];
static int caseSide[maxCases];
static uint8_t caseBoards[maxCases][maxCells];

static uint8_t goalRow[maxCells];
static uint8_t goalCol[maxCells];
static uint8_t rowOf[maxCells];
static uint8_t colOf[maxCells];
static uint8_t neighborCount[maxCells];
static uint8_t neighborCell[maxCells][4];
static uint8_t neighborDir[maxCells][4];

static uint64_t zobristTable[maxCells][maxCells];
static int hashStamp[hashMask + 1];
static uint64_t hashTableKey[hashMask + 1];
static uint16_t hashBestCost[hashMask + 1];
static int currentStamp;
static int hashLoad;

static uint8_t astarBoards[astarNodeCap][maxCells];
static int astarParent[astarNodeCap];
static uint8_t astarMove[astarNodeCap];

static int bucketStamp[maxCells];
static int bucketCount[maxCells];
static int slotKey[maxSlots];
static int slotRawScore[maxSlots];
static int slotManhattan[maxSlots];
static int slotParent[maxSlots];
static uint8_t slotMoveDir[maxSlots];
static uint64_t slotHashKey[maxSlots];
static int currentStepStamp;

static uint16_t activeSlots[2][maxSlots];
static BeamState beamPool[2][maxSlots];
static int historyParent[historyCap];
static uint8_t historyMoveDir[historyCap];
static int historyLength;

static int nextInt() {
  while (scanPos < inputLength && (inputBuffer[scanPos] < '0' || inputBuffer[scanPos] > '9')) {
    ++scanPos;
  }
  int value = 0;
  while (scanPos < inputLength && inputBuffer[scanPos] >= '0' && inputBuffer[scanPos] <= '9') {
    value = value * 10 + (inputBuffer[scanPos++] - '0');
  }
  return value;
}

static void initBoardGeometry(int side) {
  boardSide = side;
  cellCount = side * side;
  for (int cell = 0; cell < cellCount; ++cell) {
    int row = cell / side;
    int col = cell % side;
    int count = 0;
    uint8_t targetTile = cell + 1 < cellCount ? static_cast<uint8_t>(cell + 1) : 0;
    rowOf[cell] = static_cast<uint8_t>(row);
    colOf[cell] = static_cast<uint8_t>(col);
    goalRow[targetTile] = static_cast<uint8_t>(row);
    goalCol[targetTile] = static_cast<uint8_t>(col);
    for (int dir = 0; dir < 4; ++dir) {
      int nextRow = row + dirRow[dir];
      int nextCol = col + dirCol[dir];
      if (static_cast<unsigned>(nextRow) < static_cast<unsigned>(side) &&
          static_cast<unsigned>(nextCol) < static_cast<unsigned>(side)) {
        neighborCell[cell][count] = static_cast<uint8_t>(nextRow * side + nextCol);
        neighborDir[cell][count] = static_cast<uint8_t>(dir);
        ++count;
      }
    }
    neighborCount[cell] = static_cast<uint8_t>(count);
  }
  goalRow[0] = blankGoalSentinel;
  goalCol[0] = blankGoalSentinel;
}

static inline int tileDistance(int tile, int row, int col) {
  return abs(row - static_cast<int>(goalRow[tile])) + abs(col - static_cast<int>(goalCol[tile]));
}

static int totalManhattan(const uint8_t* board) {
  int sum = 0;
  for (int cell = 0; cell < cellCount; ++cell) {
    if (board[cell] != 0) {
      sum += tileDistance(board[cell], rowOf[cell], colOf[cell]);
    }
  }
  return sum;
}

static void pushMove(uint8_t* board, int& holeCell, int dir, string& moves) {
  int nextCell = holeCell + dirRow[dir] * boardSide + dirCol[dir];
  board[holeCell] = board[nextCell];
  board[nextCell] = 0;
  holeCell = nextCell;
  if (!moves.empty() && moves.back() == moveLetters[inverseDir[dir]]) {
    moves.pop_back();
  } else {
    moves.push_back(moveLetters[dir]);
  }
}

static void applyMoveSequence(uint8_t* board, int& holeCell, const string& sequence, string& moves) {
  for (char letter : sequence) {
    for (int dir = 0; dir < 4; ++dir) {
      if (moveLetters[dir] == letter) {
        pushMove(board, holeCell, dir, moves);
        break;
      }
    }
  }
}

static int rowInversions(const uint8_t* board, int row, int tile, int midCol) {
  int rowStart = row * boardSide;
  int count = 0;
  int targetCol = goalCol[tile];
  for (int col = 0; col < midCol; ++col) {
    uint8_t other = board[rowStart + col];
    count += (goalRow[other] == row) & (goalCol[other] > targetCol);
  }
  for (int col = midCol + 1; col < boardSide; ++col) {
    uint8_t other = board[rowStart + col];
    count += (goalRow[other] == row) & (goalCol[other] < targetCol);
  }
  return count;
}

static int colInversions(const uint8_t* board, int col, int tile, int midRow) {
  int count = 0;
  int targetRow = goalRow[tile];
  for (int row = 0; row < midRow; ++row) {
    uint8_t other = board[row * boardSide + col];
    count += (goalCol[other] == col) & (goalRow[other] > targetRow);
  }
  for (int row = midRow + 1; row < boardSide; ++row) {
    uint8_t other = board[row * boardSide + col];
    count += (goalCol[other] == col) & (goalRow[other] < targetRow);
  }
  return count;
}

static int lineConflicts(const uint8_t* board, int fixedCoord, int lowCoord, int highCoord, bool isRow) {
  int maxGoal = -1;
  int conflicts = 0;
  int base = isRow ? fixedCoord * boardSide : fixedCoord;
  int stride = isRow ? 1 : boardSide;
  uint8_t* fixedGoal = isRow ? goalRow : goalCol;
  uint8_t* axisGoal = isRow ? goalCol : goalRow;
  for (int coord = lowCoord; coord <= highCoord; ++coord) {
    uint8_t tile = board[base + coord * stride];
    if (tile != 0 && fixedGoal[tile] == fixedCoord) {
      if (axisGoal[tile] > maxGoal) {
        maxGoal = axisGoal[tile];
      } else {
        ++conflicts;
      }
    }
  }
  return conflicts;
}

static int queryAStarCost(uint64_t hashKey) {
  int slot = static_cast<int>(hashKey & hashMask);
  while (hashStamp[slot] == currentStamp) {
    if (hashTableKey[slot] == hashKey) {
      return hashBestCost[slot];
    }
    slot = (slot + 1) & hashMask;
  }
  return missingCost;
}

static bool relaxAStarCost(uint64_t hashKey, int costSoFar) {
  int slot = static_cast<int>(hashKey & hashMask);
  while (hashStamp[slot] == currentStamp) {
    if (hashTableKey[slot] == hashKey) {
      if (costSoFar < hashBestCost[slot]) {
        hashBestCost[slot] = static_cast<uint16_t>(costSoFar);
        return true;
      }
      return false;
    }
    slot = (slot + 1) & hashMask;
  }
  hashStamp[slot] = currentStamp;
  hashTableKey[slot] = hashKey;
  hashBestCost[slot] = static_cast<uint16_t>(costSoFar);
  return true;
}

static bool insertBeamHash(uint64_t hashKey) {
  if (hashLoad >= hashResetLoad) {
    ++currentStamp;
    hashLoad = 0;
  }
  int slot = static_cast<int>(hashKey & hashMask);
  while (hashStamp[slot] == currentStamp) {
    if (hashTableKey[slot] == hashKey) {
      return false;
    }
    slot = (slot + 1) & hashMask;
  }
  hashStamp[slot] = currentStamp;
  hashTableKey[slot] = hashKey;
  ++hashLoad;
  return true;
}

static bool solveBoxAStar(
    const uint8_t* startBoard,
    int rowLow,
    int rowHigh,
    int colLow,
    int colHigh,
    int targetHole,
    int weight,
    int maxExpansions,
    string& outMoves) {
  int startManhattan = 0;
  int startConflicts = 0;
  int startHole = 0;
  uint64_t startHash = 0;
  for (int row = rowLow; row <= rowHigh; ++row) {
    for (int col = colLow; col <= colHigh; ++col) {
      int cell = row * boardSide + col;
      uint8_t tile = startBoard[cell];
      startHash ^= zobristTable[cell][tile];
      if (tile == 0) {
        startHole = cell;
      } else {
        startManhattan += tileDistance(tile, row, col);
      }
    }
    startConflicts += lineConflicts(startBoard, row, colLow, colHigh, true) * 2;
  }
  for (int col = colLow; col <= colHigh; ++col) {
    startConflicts += lineConflicts(startBoard, col, rowLow, rowHigh, false) * 2;
  }
  if (startManhattan == 0 && (targetHole < 0 || startHole == targetHole)) {
    outMoves.clear();
    return true;
  }
  ++currentStamp;
  relaxAStarCost(startHash, 0);
  memcpy(astarBoards[0], startBoard, cellCount);
  astarParent[0] = -1;
  int nodeCount = 1;
  int expanded = 0;
  priority_queue<AStarNode, vector<AStarNode>, greater<AStarNode>> openSet;
  openSet.push({
      weight * (startManhattan + startConflicts),
      0,
      startManhattan,
      startConflicts,
      0,
      static_cast<uint8_t>(startHole),
      startHash
  });
  while (!openSet.empty() && expanded < maxExpansions) {
    AStarNode current = openSet.top();
    openSet.pop();
    if (current.steps > queryAStarCost(current.hashKey)) {
      continue;
    }
    ++expanded;
    int holeRow = rowOf[current.holeCell];
    int holeCol = colOf[current.holeCell];
    int nextSteps = current.steps + 1;
    uint8_t* board = astarBoards[current.nodeId];
    for (int dir = 0; dir < 4; ++dir) {
      int nextRow = holeRow + dirRow[dir];
      int nextCol = holeCol + dirCol[dir];
      if (nextRow < rowLow || nextRow > rowHigh || nextCol < colLow || nextCol > colHigh) {
        continue;
      }
      int nextHole = nextRow * boardSide + nextCol;
      uint8_t tile = board[nextHole];
      int nextManhattan = current.manhattan + tileDistance(tile, holeRow, holeCol) - tileDistance(tile, nextRow, nextCol);
      if (nextManhattan == 0 && (targetHole < 0 || nextHole == targetHole)) {
        outMoves.assign(1, moveLetters[dir]);
        for (int idx = current.nodeId; astarParent[idx] != -1; idx = astarParent[idx]) {
          outMoves.push_back(moveLetters[astarMove[idx]]);
        }
        reverse(outMoves.begin(), outMoves.end());
        return true;
      }
      if (nodeCount >= astarNodeCap) {
        return false;
      }
      uint64_t nextHash = current.hashKey ^
          zobristTable[nextHole][tile] ^
          zobristTable[current.holeCell][tile] ^
          zobristTable[current.holeCell][0] ^
          zobristTable[nextHole][0];
      if (!relaxAStarCost(nextHash, nextSteps)) {
        continue;
      }
      uint8_t* nextBoard = astarBoards[nodeCount];
      memcpy(nextBoard, board, cellCount);
      nextBoard[current.holeCell] = tile;
      nextBoard[nextHole] = 0;
      bool isVertical = dir < 2;
      int newFixed = isVertical ? nextRow : nextCol;
      int oldFixed = isVertical ? holeRow : holeCol;
      int lo = isVertical ? colLow : rowLow;
      int hi = isVertical ? colHigh : rowHigh;
      int tileFixedGoal = isVertical ? goalRow[tile] : goalCol[tile];
      int nextConflicts = current.linearConflict;
      if (tileFixedGoal == newFixed) {
        nextConflicts += (lineConflicts(nextBoard, newFixed, lo, hi, isVertical) -
                          lineConflicts(board, newFixed, lo, hi, isVertical)) * 2;
      } else if (tileFixedGoal == oldFixed) {
        nextConflicts += (lineConflicts(nextBoard, oldFixed, lo, hi, isVertical) -
                          lineConflicts(board, oldFixed, lo, hi, isVertical)) * 2;
      }
      astarParent[nodeCount] = current.nodeId;
      astarMove[nodeCount] = static_cast<uint8_t>(dir);
      openSet.push({
          nextSteps * 10 + weight * (nextManhattan + nextConflicts),
          nextSteps,
          nextManhattan,
          nextConflicts,
          nodeCount++,
          static_cast<uint8_t>(nextHole),
          nextHash
      });
    }
  }
  return false;
}

static int runHoleBeam(
    const uint8_t* startBoard,
    int startHole,
    int beamWidth,
    int slotLimit,
    int maxSteps,
    int stallLimit,
    int invWeight,
    bool useHash,
    uint8_t* bestBoard,
    int& bestHole,
    string& outMoves) {
  int startManhattan = 0;
  int startScore = 0;
  uint64_t startHash = 0;
  for (int cell = 0; cell < cellCount; ++cell) {
    uint8_t tile = startBoard[cell];
    if (useHash) {
      startHash ^= zobristTable[cell][tile];
    }
    if (tile != 0) {
      int dist = tileDistance(tile, rowOf[cell], colOf[cell]);
      startManhattan += dist;
      startScore += potentialTable[dist];
    }
  }
  memcpy(bestBoard, startBoard, cellCount);
  bestHole = startHole;
  outMoves.clear();
  if (startManhattan == 0) {
    return 0;
  }
  int rootSlot = startHole << 2;
  int copyBytes = boardSide <= 8 ? 64 : maxCells;
  BeamState& root = beamPool[0][rootSlot];
  memcpy(root.board, startBoard, cellCount);
  root.rawScore = startScore;
  root.manhattan = static_cast<int16_t>(startManhattan);
  root.prevDir = 4;
  root.historyIndex = 0;
  root.hashKey = startHash;
  if (useHash) {
    ++currentStamp;
    hashLoad = 0;
    insertBeamHash(startHash);
  }
  historyLength = 1;
  historyParent[0] = -1;
  int curBuf = 0;
  int activeCount = 1;
  int bestManhattan = startManhattan;
  int bestHistory = 0;
  int stallSteps = 0;
  activeSlots[0][0] = static_cast<uint16_t>(rootSlot);
  for (int step = 1; step <= maxSteps; ++step) {
    ++currentStepStamp;
    int nextBuf = curBuf ^ 1;
    int candCount = 0;
    bool useAdjacentBonus = bestManhattan <= 60;
    for (int activeIdx = 0; activeIdx < activeCount; ++activeIdx) {
      int parentSlot = activeSlots[curBuf][activeIdx];
      int parentHole = parentSlot >> 2;
      BeamState& parent = beamPool[curBuf][parentSlot];
      uint8_t* parentBoard = parent.board;
      int holeRow = rowOf[parentHole];
      int holeCol = colOf[parentHole];
      for (int nbIdx = 0; nbIdx < neighborCount[parentHole]; ++nbIdx) {
        int dir = neighborDir[parentHole][nbIdx];
        if (dir == inverseDir[parent.prevDir]) {
          continue;
        }
        int nextHole = neighborCell[parentHole][nbIdx];
        uint8_t tile = parentBoard[nextHole];
        uint64_t nextHash = 0;
        if (useHash) {
          nextHash = parent.hashKey ^
              zobristTable[nextHole][tile] ^
              zobristTable[parentHole][tile] ^
              zobristTable[parentHole][0] ^
              zobristTable[nextHole][0];
          if (!insertBeamHash(nextHash)) {
            continue;
          }
        }
        int nextRow = rowOf[nextHole];
        int nextCol = colOf[nextHole];
        int oldDist = tileDistance(tile, nextRow, nextCol);
        int newDist = tileDistance(tile, holeRow, holeCol);
        int nextManhattan = parent.manhattan + newDist - oldDist;
        if (nextManhattan == 0) {
          memcpy(bestBoard, parentBoard, cellCount);
          bestBoard[parentHole] = tile;
          bestBoard[nextHole] = 0;
          bestHole = nextHole;
          bestManhattan = 0;
          bestHistory = historyLength++;
          historyParent[bestHistory] = parent.historyIndex;
          historyMoveDir[bestHistory] = static_cast<uint8_t>(dir);
          step = maxSteps + 1;
          activeIdx = activeCount;
          break;
        }
        int rawScore = parent.rawScore + potentialTable[newDist] - potentialTable[oldDist];
        int bonus = 0;
        if (dir < 2) {
          if (goalRow[tile] == holeRow) {
            rawScore += rowInversions(parentBoard, holeRow, tile, holeCol) * invWeight;
          } else if (goalRow[tile] == nextRow) {
            rawScore -= rowInversions(parentBoard, nextRow, tile, nextCol) * invWeight;
          }
        } else {
          if (goalCol[tile] == holeCol) {
            rawScore += colInversions(parentBoard, holeCol, tile, holeRow) * invWeight;
          } else if (goalCol[tile] == nextCol) {
            rawScore -= colInversions(parentBoard, nextCol, tile, nextRow) * invWeight;
          }
        }
        if (useAdjacentBonus) {
          for (int adjIdx = 0; adjIdx < neighborCount[nextHole]; ++adjIdx) {
            int adjCell = neighborCell[nextHole][adjIdx];
            uint8_t adjTile = adjCell == parentHole ? tile : parentBoard[adjCell];
            if (adjTile != 0 && adjTile != adjCell + 1) {
              bonus = 10;
              break;
            }
          }
        }
        int key = rawScore - bonus;
        int chosenSlot = -1;
        if (slotLimit == 1) {
          int singleSlot = nextHole << 2;
          if (bucketStamp[nextHole] != currentStepStamp) {
            bucketStamp[nextHole] = currentStepStamp;
            activeSlots[nextBuf][candCount++] = static_cast<uint16_t>(singleSlot);
            chosenSlot = singleSlot;
          } else if (key < slotKey[singleSlot]) {
            chosenSlot = singleSlot;
          }
        } else {
          if (bucketStamp[nextHole] != currentStepStamp) {
            bucketStamp[nextHole] = currentStepStamp;
            bucketCount[nextHole] = 0;
          }
          if (bucketCount[nextHole] < slotLimit) {
            chosenSlot = (nextHole << 2) | bucketCount[nextHole]++;
            activeSlots[nextBuf][candCount++] = static_cast<uint16_t>(chosenSlot);
          } else {
            int worstSlot = nextHole << 2;
            for (int slotOffset = 1; slotOffset < slotLimit; ++slotOffset) {
              int candSlot = (nextHole << 2) | slotOffset;
              if (slotKey[candSlot] > slotKey[worstSlot]) {
                worstSlot = candSlot;
              }
            }
            if (key < slotKey[worstSlot]) {
              chosenSlot = worstSlot;
            }
          }
        }
        if (chosenSlot >= 0) {
          slotKey[chosenSlot] = key;
          slotRawScore[chosenSlot] = rawScore;
          slotManhattan[chosenSlot] = nextManhattan;
          slotParent[chosenSlot] = parentSlot;
          slotMoveDir[chosenSlot] = static_cast<uint8_t>(dir);
          slotHashKey[chosenSlot] = nextHash;
        }
      }
    }
    if (bestManhattan == 0 || candCount == 0) {
      break;
    }
    if (candCount > beamWidth) {
      nth_element(
          activeSlots[nextBuf],
          activeSlots[nextBuf] + beamWidth,
          activeSlots[nextBuf] + candCount,
          [](uint16_t leftSlot, uint16_t rightSlot) {
            return slotKey[leftSlot] < slotKey[rightSlot];
          });
      candCount = beamWidth;
    }
    bool improved = false;
    for (int activeIdx = 0; activeIdx < candCount; ++activeIdx) {
      if (historyLength >= historyCap - 2) {
        candCount = activeIdx;
        break;
      }
      int chosenSlot = activeSlots[nextBuf][activeIdx];
      int nextHole = chosenSlot >> 2;
      int parentSlot = slotParent[chosenSlot];
      int parentHole = parentSlot >> 2;
      int histIdx = historyLength++;
      historyParent[histIdx] = beamPool[curBuf][parentSlot].historyIndex;
      historyMoveDir[histIdx] = slotMoveDir[chosenSlot];
      BeamState& dest = beamPool[nextBuf][chosenSlot];
      memcpy(dest.board, beamPool[curBuf][parentSlot].board, copyBytes);
      dest.board[parentHole] = dest.board[nextHole];
      dest.board[nextHole] = 0;
      dest.rawScore = slotRawScore[chosenSlot];
      dest.manhattan = static_cast<int16_t>(slotManhattan[chosenSlot]);
      dest.prevDir = slotMoveDir[chosenSlot];
      dest.historyIndex = histIdx;
      dest.hashKey = slotHashKey[chosenSlot];
      if (dest.manhattan < bestManhattan) {
        bestManhattan = dest.manhattan;
        bestHistory = histIdx;
        bestHole = nextHole;
        memcpy(bestBoard, dest.board, cellCount);
        improved = true;
      }
    }
    curBuf = nextBuf;
    activeCount = candCount;
    if (historyLength >= historyCap - 4 || (!improved && ++stallSteps >= stallLimit)) {
      break;
    }
    if (improved) {
      stallSteps = 0;
    }
  }
  for (int histIdx = bestHistory; historyParent[histIdx] != -1; histIdx = historyParent[histIdx]) {
    outMoves.push_back(moveLetters[historyMoveDir[histIdx]]);
  }
  reverse(outMoves.begin(), outMoves.end());
  return bestManhattan;
}

static void solveLayerBox(
    uint8_t* board,
    int& holeCell,
    int rowLow,
    int rowHigh,
    int colLow,
    int colHigh,
    string& moves) {
  bool locked[maxCells];
  for (int cell = 0; cell < cellCount; ++cell) {
    locked[cell] = rowOf[cell] < rowLow || rowOf[cell] > rowHigh ||
                   colOf[cell] < colLow || colOf[cell] > colHigh;
  }
  auto routeTileOrHole = [&](int targetTile, int destCell) {
    static int seenStamp[maxCells * 128];
    static int bfsStamp;
    static int16_t queueBuf[maxCells * 128];
    static int16_t prevState[maxCells * 128];
    static uint8_t prevMove[maxCells * 128];
    ++bfsStamp;
    int startState = holeCell;
    int head = 0;
    int tail = 0;
    int goalState = -1;
    if (targetTile >= 0) {
      int tileCell = 0;
      for (int cell = 0; cell < cellCount; ++cell) {
        if (board[cell] == targetTile) {
          tileCell = cell;
        }
      }
      if (tileCell == destCell) {
        return;
      }
      startState = (tileCell << 7) | holeCell;
    } else if (holeCell == destCell) {
      return;
    }
    queueBuf[tail++] = static_cast<int16_t>(startState);
    seenStamp[startState] = bfsStamp;
    while (head < tail) {
      int state = queueBuf[head++];
      int curTileCell = targetTile >= 0 ? (state >> 7) : -1;
      int curHole = targetTile >= 0 ? (state & 127) : state;
      for (int nbIdx = 0; nbIdx < neighborCount[curHole]; ++nbIdx) {
        int nextHole = neighborCell[curHole][nbIdx];
        if (locked[nextHole]) {
          continue;
        }
        int nextState = targetTile >= 0
            ? (((nextHole == curTileCell ? curHole : curTileCell) << 7) | nextHole)
            : nextHole;
        if (seenStamp[nextState] == bfsStamp) {
          continue;
        }
        seenStamp[nextState] = bfsStamp;
        prevState[nextState] = static_cast<int16_t>(state);
        prevMove[nextState] = neighborDir[curHole][nbIdx];
        int checkPos = targetTile >= 0 ? (nextState >> 7) : nextState;
        if (checkPos == destCell) {
          goalState = nextState;
          head = tail;
          break;
        }
        queueBuf[tail++] = static_cast<int16_t>(nextState);
      }
    }
    string reversedMoves;
    for (int state = goalState; state != startState; state = prevState[state]) {
      reversedMoves.push_back(prevMove[state]);
    }
    for (int idx = static_cast<int>(reversedMoves.size()) - 1; idx >= 0; --idx) {
      pushMove(board, holeCell, reversedMoves[idx], moves);
    }
  };
  int curRow = rowLow;
  int curCol = colLow;
  while (rowHigh - curRow >= 2 && colHigh - curCol >= 2 &&
         (rowHigh - curRow >= 3 || colHigh - curCol >= 3)) {
    bool isRow = rowHigh - curRow >= colHigh - curCol;
    int lo = isRow ? curCol : curRow;
    int hi = isRow ? colHigh : rowHigh;
    int stepAlong = isRow ? 1 : boardSide;
    int stepAcross = isRow ? boardSide : 1;
    int lineBase = isRow ? curRow * boardSide : curCol;
    bool alreadySolved = true;
    for (int coord = lo; coord <= hi; ++coord) {
      if (board[lineBase + coord * stepAlong] != lineBase + coord * stepAlong + 1) {
        alreadySolved = false;
      }
    }
    if (!alreadySolved) {
      for (int coord = lo; coord <= hi - 2; ++coord) {
        int destCell = lineBase + coord * stepAlong;
        routeTileOrHole(destCell + 1, destCell);
        locked[destCell] = true;
      }
      int firstCorner = lineBase + (hi - 1) * stepAlong;
      int secondCorner = firstCorner + stepAlong;
      int holeEntry = firstCorner + stepAcross;
      int parkCell = secondCorner + stepAcross;
      if (board[firstCorner] != firstCorner + 1 || board[secondCorner] != secondCorner + 1) {
        routeTileOrHole(firstCorner + 1, secondCorner);
        if (board[firstCorner] != secondCorner + 1 && holeCell == firstCorner) {
          pushMove(board, holeCell, isRow ? 1 : 3, moves);
        }
        if (board[firstCorner] == secondCorner + 1) {
          locked[firstCorner] = true;
          locked[secondCorner] = true;
          routeTileOrHole(-1, holeEntry);
          locked[firstCorner] = false;
          locked[secondCorner] = false;
          applyMoveSequence(board, holeCell, isRow ? "URDDLURULDDRULURD" : "LDRURDLLURDRULLDR", moves);
        } else {
          locked[firstCorner] = true;
          locked[secondCorner] = true;
          routeTileOrHole(secondCorner + 1, parkCell);
          locked[firstCorner] = false;
          locked[parkCell] = true;
          routeTileOrHole(-1, holeEntry);
          locked[parkCell] = false;
          locked[secondCorner] = false;
          applyMoveSequence(board, holeCell, isRow ? "URD" : "LDR", moves);
        }
      }
      locked[firstCorner] = true;
      locked[secondCorner] = true;
    } else {
      for (int coord = lo; coord <= hi; ++coord) {
        locked[lineBase + coord * stepAlong] = true;
      }
    }
    if (isRow) {
      ++curRow;
    } else {
      ++curCol;
    }
  }
  string tailMoves;
  solveBoxAStar(board, curRow, rowHigh, curCol, colHigh, rowHigh * boardSide + colHigh, 10, 40000, tailMoves);
  applyMoveSequence(board, holeCell, tailMoves, moves);
}

static bool isEvenClosedBox(const uint8_t* board, int rowLow, int rowHigh, int colLow, int colHigh, int endCell) {
  int values[maxCells];
  int valueCount = 0;
  int inversions = 0;
  for (int row = rowLow; row <= rowHigh; ++row) {
    for (int col = colLow; col <= colHigh; ++col) {
      int cell = row * boardSide + col;
      if (cell == endCell) {
        continue;
      }
      uint8_t tile = board[cell];
      if (tile == 0) {
        return false;
      }
      int targetRow = goalRow[tile];
      int targetCol = goalCol[tile];
      if (targetRow < rowLow || targetRow > rowHigh ||
          targetCol < colLow || targetCol > colHigh ||
          targetRow * boardSide + targetCol == endCell) {
        return false;
      }
      values[valueCount++] = tile;
    }
  }
  for (int leftIdx = 0; leftIdx < valueCount; ++leftIdx) {
    for (int rightIdx = leftIdx + 1; rightIdx < valueCount; ++rightIdx) {
      if (values[leftIdx] > values[rightIdx]) {
        ++inversions;
      }
    }
  }
  return (inversions & 1) == 0;
}

static void finishResidualBox(uint8_t* board, int& holeCell, string& moves) {
  while (rowOf[holeCell] < boardSide - 1) {
    pushMove(board, holeCell, 1, moves);
  }
  while (colOf[holeCell] < boardSide - 1) {
    pushMove(board, holeCell, 3, moves);
  }
  if (totalManhattan(board) == 0) {
    return;
  }
  int rowLow = boardSide;
  int rowHigh = -1;
  int colLow = boardSide;
  int colHigh = -1;
  for (int cell = 0; cell < cellCount - 1; ++cell) {
    if (board[cell] != cell + 1) {
      rowLow = min(rowLow, static_cast<int>(rowOf[cell]));
      rowHigh = max(rowHigh, static_cast<int>(rowOf[cell]));
      colLow = min(colLow, static_cast<int>(colOf[cell]));
      colHigh = max(colHigh, static_cast<int>(colOf[cell]));
    }
  }
  while (rowHigh - rowLow + 1 < 3) {
    if (rowHigh < boardSide - 1) {
      ++rowHigh;
    } else {
      --rowLow;
    }
  }
  while (colHigh - colLow + 1 < 3) {
    if (colHigh < boardSide - 1) {
      ++colHigh;
    } else {
      --colLow;
    }
  }
  while (rowLow > 0 || colLow > 0 || rowHigh < boardSide - 1 || colHigh < boardSide - 1) {
    int endCell = rowHigh * boardSide + colHigh;
    if ((endCell == cellCount - 1 || board[endCell] == endCell + 1) &&
        (endCell == cellCount - 1 || isEvenClosedBox(board, rowLow, rowHigh, colLow, colHigh, endCell))) {
      string pathOut;
      string boxMoves;
      while (rowOf[holeCell] > rowHigh) {
        pathOut.push_back(0);
        pushMove(board, holeCell, 0, moves);
      }
      while (colOf[holeCell] > colHigh) {
        pathOut.push_back(2);
        pushMove(board, holeCell, 2, moves);
      }
      if ((rowHigh - rowLow + 1) * (colHigh - colLow + 1) <= 16 &&
          solveBoxAStar(board, rowLow, rowHigh, colLow, colHigh, endCell, 13, 4000, boxMoves)) {
        applyMoveSequence(board, holeCell, boxMoves, moves);
      } else {
        solveLayerBox(board, holeCell, rowLow, rowHigh, colLow, colHigh, moves);
      }
      for (int idx = static_cast<int>(pathOut.size()) - 1; idx >= 0; --idx) {
        pushMove(board, holeCell, inverseDir[static_cast<int>(pathOut[idx])], moves);
      }
      return;
    }
    if (rowHigh < boardSide - 1) {
      ++rowHigh;
    } else if (colHigh < boardSide - 1) {
      ++colHigh;
    } else if (rowLow > 0) {
      --rowLow;
    } else {
      --colLow;
    }
  }
  solveLayerBox(board, holeCell, 0, boardSide - 1, 0, boardSide - 1, moves);
}

static void solveCase(int caseIndex, int totalCubicWeight) {
  initBoardGeometry(caseSide[caseIndex]);
  uint8_t* startBoard = caseBoards[caseIndex];
  int startHole = 0;
  int startManhattan = totalManhattan(startBoard);
  for (int cell = 0; cell < cellCount; ++cell) {
    if (startBoard[cell] == 0) {
      startHole = cell;
    }
  }
  string bestMoves;
  string beamMoves;
  string polishMoves;
  uint8_t midBoard[maxCells];
  uint8_t polishBoard[maxCells];
  int midHole = 0;
  int polishHole = 0;
  bool astarSolved = false;
  bool lightBudget = totalCubicWeight < 115000;
  if (startManhattan == 0 && startHole == cellCount - 1) {
    outputBuffer.push_back('\n');
    return;
  }
  if (startManhattan <= 16 &&
      solveBoxAStar(startBoard, 0, boardSide - 1, 0, boardSide - 1, cellCount - 1, 10, 4000, bestMoves)) {
    outputBuffer.append(bestMoves);
    outputBuffer.push_back('\n');
    return;
  }
  if (boardSide == 3) {
    if (!solveBoxAStar(startBoard, 0, 2, 0, 2, 8, 10, 6000, bestMoves)) {
      solveBoxAStar(startBoard, 0, 2, 0, 2, 8, 14, 6000, bestMoves);
    }
  } else if (boardSide == 4) {
    astarSolved = solveBoxAStar(startBoard, 0, 3, 0, 3, 15, 13, lightBudget ? 2200 : 1400, bestMoves);
    if (!astarSolved && lightBudget) {
      astarSolved = solveBoxAStar(startBoard, 0, 3, 0, 3, 15, 17, 2200, bestMoves);
    }
    int residual = runHoleBeam(startBoard, startHole, lightBudget ? 32 : 28, 4, 110, 35, 45, true, midBoard, midHole, beamMoves);
    if (residual > 0) {
      finishResidualBox(midBoard, midHole, beamMoves);
    }
    if (!astarSolved || beamMoves.size() < bestMoves.size()) {
      bestMoves = beamMoves;
    }
  } else {
    static const uint8_t paramTable[6][6] = {
        {36, 28, 3, 26, 55, 1},
        {36, 26, 2, 40, 60, 1},
        {32, 24, 2, 60, 65, 1},
        {30, 22, 1, 115, 65, 0},
        {28, 18, 1, 135, 65, 0},
        {26, 14, 1, 170, 65, 0}
    };
    const uint8_t* rowParams = paramTable[boardSide - 5];
    int beamWidth = lightBudget ? rowParams[0] : (boardSide == 10 && totalCubicWeight < 150000 ? 20 : rowParams[1]);
    int slotLimit = rowParams[2];
    int maxSteps = boardSide == 10 && !lightBudget ? 1420 : rowParams[3] * 10;
    int invWeight = rowParams[4];
    bool useHash = rowParams[5] != 0;
    int residual = runHoleBeam(startBoard, startHole, beamWidth, slotLimit, maxSteps, 55, invWeight, useHash, midBoard, midHole, beamMoves);
    if (boardSide >= 8 && residual > 0 && residual <= 48) {
      int polishedResidual = runHoleBeam(midBoard, midHole, 36, 2, 180, 50, 80, true, polishBoard, polishHole, polishMoves);
      if (polishedResidual < residual) {
        memcpy(midBoard, polishBoard, cellCount);
        midHole = polishHole;
        beamMoves.append(polishMoves);
        residual = polishedResidual;
      }
    }
    if (residual > 0) {
      finishResidualBox(midBoard, midHole, beamMoves);
    }
    bestMoves = beamMoves;
  }
  outputBuffer.append(bestMoves);
  outputBuffer.push_back('\n');
}

int main() {
  for (int dist = 0; dist < 20; ++dist) {
    potentialTable[dist] = static_cast<int>(lround(10.0 * pow(static_cast<double>(dist), 1.8)));
  }
  uint64_t seed = 123456789ULL;
  for (int cell = 0; cell < maxCells; ++cell) {
    for (int tile = 0; tile < maxCells; ++tile) {
      seed = seed * 6364136223846793005ULL + 1442695040888963407ULL;
      zobristTable[cell][tile] = seed;
    }
  }
  inputLength = fread(inputBuffer, 1, sizeof(inputBuffer), stdin);
  int testCount = nextInt();
  int totalCubicWeight = 0;
  for (int caseIdx = 0; caseIdx < testCount; ++caseIdx) {
    int side = nextInt();
    caseSide[caseIdx] = side;
    totalCubicWeight += side * side * side;
    for (int cell = 0; cell < side * side; ++cell) {
      caseBoards[caseIdx][cell] = static_cast<uint8_t>(nextInt());
    }
  }
  for (int caseIdx = 0; caseIdx < testCount; ++caseIdx) {
    solveCase(caseIdx, totalCubicWeight);
    if (outputBuffer.size() >= flushBlockBytes) {
      fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
      outputBuffer.clear();
    }
  }
  if (!outputBuffer.empty()) {
    fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }
  return 0;
}
