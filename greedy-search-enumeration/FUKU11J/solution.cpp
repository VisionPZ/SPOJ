#pragma GCC optimize("O3")
#include <cstdio>
#include <cstring>

namespace {

constexpr int maxTownCount = 50;
constexpr int maxRoadCount = 2450;
constexpr int infinityValue = 1000000000;
constexpr int maxMaskStates = 102400;

char inputChunk[1 << 16];
int inputChunkLength = 0;
int inputChunkPosition = 0;

int readCharacter() {
  if (inputChunkPosition >= inputChunkLength) {
    inputChunkLength = static_cast<int>(fread(inputChunk, 1, sizeof(inputChunk), stdin));
    inputChunkPosition = 0;
    if (inputChunkLength <= 0) return -1;
  }
  return static_cast<unsigned char>(inputChunk[inputChunkPosition++]);
}

int readInteger() {
  int character = readCharacter();
  while (character >= 0 && (character < '0' || character > '9')) character = readCharacter();
  if (character < 0) return -1;
  int value = 0;
  while (character >= '0' && character <= '9') {
    value = value * 10 + (character - '0');
    character = readCharacter();
  }
  return value;
}

char outputChunk[1 << 17];
int outputChunkLength = 0;

void flushOutput() {
  if (outputChunkLength > 0) {
    fwrite(outputChunk, 1, static_cast<size_t>(outputChunkLength), stdout);
    outputChunkLength = 0;
  }
}

void writeInteger(int value) {
  if (outputChunkLength + 16 > static_cast<int>(sizeof(outputChunk))) flushOutput();
  if (value < 0) {
    outputChunk[outputChunkLength++] = '-';
    value = -value;
  }
  char digits[12];
  int digitCount = 0;
  do {
    digits[digitCount++] = static_cast<char>('0' + value % 10);
    value /= 10;
  } while (value > 0);
  while (digitCount > 0) outputChunk[outputChunkLength++] = digits[--digitCount];
  outputChunk[outputChunkLength++] = '\n';
}

int townCount = 0;
int roadAmount = 0;
int visaFee[maxTownCount];
int townAltitude[maxTownCount];
int roadFirst[maxRoadCount];
int roadSecond[maxRoadCount];
int roadLeastCost[maxTownCount][maxTownCount];
int distanceTable[2][maxTownCount][maxTownCount];
int levelTowns[maxTownCount];
int levelSlot[maxTownCount];
int levelFee[maxTownCount];
int levelMoveOut[maxTownCount][maxTownCount];
int levelMoveBack[maxTownCount][maxTownCount];
int entryFromBelowFirst[maxTownCount][maxTownCount];
int entryFromBelowSecond[maxTownCount][maxTownCount];
int jointEntryCost[maxTownCount][maxTownCount];
int levelDistance[maxTownCount];
bool levelDone[maxTownCount];
bool entryUsedFirst[maxTownCount];
bool entryUsedSecond[maxTownCount];
bool entryReachFirst[maxTownCount][maxTownCount];
bool entryReachBack[maxTownCount][maxTownCount];
bool reachPair[maxTownCount * maxTownCount];
bool pairSettled[maxTownCount * maxTownCount];
int searchQueue[maxTownCount];
int maskDistance[maxMaskStates];
int touchedStates[maxMaskStates];
int touchedStateCount = 0;
int heapKeys[maxMaskStates + 1];
int heapStates[maxMaskStates + 1];
int heapPosition[maxMaskStates];
int heapLength = 0;

void heapSwap(int firstPosition, int secondPosition) {
  int firstKey = heapKeys[firstPosition];
  int firstState = heapStates[firstPosition];
  heapKeys[firstPosition] = heapKeys[secondPosition];
  heapStates[firstPosition] = heapStates[secondPosition];
  heapKeys[secondPosition] = firstKey;
  heapStates[secondPosition] = firstState;
  heapPosition[heapStates[firstPosition]] = firstPosition;
  heapPosition[heapStates[secondPosition]] = secondPosition;
}

void heapSiftUp(int position) {
  while (position > 1) {
    int parent = position >> 1;
    if (heapKeys[parent] <= heapKeys[position]) break;
    heapSwap(parent, position);
    position = parent;
  }
}

void heapSiftDown(int position) {
  while (true) {
    int left = position << 1;
    if (left > heapLength) break;
    int right = left + 1;
    int smaller = left;
    if (right <= heapLength && heapKeys[right] < heapKeys[left]) smaller = right;
    if (heapKeys[position] <= heapKeys[smaller]) break;
    heapSwap(position, smaller);
    position = smaller;
  }
}

void heapInsert(int stateIndex, int keyValue) {
  int position = ++heapLength;
  heapKeys[position] = keyValue;
  heapStates[position] = stateIndex;
  heapPosition[stateIndex] = position;
  heapSiftUp(position);
}

void heapDecrease(int stateIndex, int keyValue) {
  int position = heapPosition[stateIndex];
  heapKeys[position] = keyValue;
  heapSiftUp(position);
}

int heapRemoveTop() {
  int topState = heapStates[1];
  heapPosition[topState] = 0;
  if (heapLength > 1) {
    heapKeys[1] = heapKeys[heapLength];
    heapStates[1] = heapStates[heapLength];
    heapPosition[heapStates[1]] = 1;
  }
  --heapLength;
  if (heapLength > 0) heapSiftDown(1);
  return topState;
}

void resetMaskSearch() {
  for (int index = 0; index < touchedStateCount; ++index) {
    maskDistance[touchedStates[index]] = infinityValue;
    heapPosition[touchedStates[index]] = 0;
  }
  touchedStateCount = 0;
  heapLength = 0;
}

void relaxMaskState(int stateIndex, int keyValue) {
  if (keyValue < maskDistance[stateIndex]) {
    if (maskDistance[stateIndex] >= infinityValue) touchedStates[touchedStateCount++] = stateIndex;
    maskDistance[stateIndex] = keyValue;
    if (heapPosition[stateIndex] > 0) heapDecrease(stateIndex, keyValue);
    else heapInsert(stateIndex, keyValue);
  }
}

void markReachableFrom(int startSlot, int levelSize, int moveTable[maxTownCount][maxTownCount], bool destination[maxTownCount]) {
  for (int i = 0; i < levelSize; ++i) destination[i] = false;
  int head = 0;
  int tail = 0;
  destination[startSlot] = true;
  searchQueue[tail++] = startSlot;
  while (head < tail) {
    int i = searchQueue[head++];
    for (int j = 0; j < levelSize; ++j)
      if (!destination[j] && moveTable[i][j] < infinityValue) {
        destination[j] = true;
        searchQueue[tail++] = j;
      }
  }
}

int solveDataset() {
  int (*currentTable)[maxTownCount] = distanceTable[0];
  int (*nextTable)[maxTownCount] = distanceTable[1];
  for (int first = 0; first < townCount; ++first)
    for (int second = 0; second < townCount; ++second)
      currentTable[first][second] = infinityValue;
  currentTable[0][0] = 0;

  int levelValues[maxTownCount];
  int levelValueCount = 0;
  for (int town = 0; town < townCount; ++town) {
    int value = townAltitude[town];
    bool present = false;
    for (int index = 0; index < levelValueCount; ++index)
      if (levelValues[index] == value) present = true;
    if (!present) levelValues[levelValueCount++] = value;
  }
  for (int index = 1; index < levelValueCount; ++index) {
    int value = levelValues[index];
    int position = index - 1;
    while (position >= 0 && levelValues[position] > value) {
      levelValues[position + 1] = levelValues[position];
      --position;
    }
    levelValues[position + 1] = value;
  }

  resetMaskSearch();

  for (int levelIndex = 0; levelIndex < levelValueCount; ++levelIndex) {
    int levelValue = levelValues[levelIndex];
    int levelSize = 0;
    for (int town = 0; town < townCount; ++town) levelSlot[town] = -1;
    for (int town = 0; town < townCount; ++town)
      if (townAltitude[town] == levelValue) {
        levelSlot[town] = levelSize;
        levelTowns[levelSize++] = town;
      }
    memcpy(nextTable, currentTable, sizeof(distanceTable[0]));

    for (int i = 0; i < levelSize; ++i) {
      levelFee[i] = visaFee[levelTowns[i]];
      for (int j = 0; j < levelSize; ++j) {
        levelMoveOut[i][j] = roadLeastCost[levelTowns[i]][levelTowns[j]];
        levelMoveBack[i][j] = roadLeastCost[levelTowns[j]][levelTowns[i]];
      }
    }
    for (int second = 0; second < townCount; ++second)
      for (int i = 0; i < levelSize; ++i) entryFromBelowFirst[second][i] = infinityValue;
    for (int first = 0; first < townCount; ++first)
      for (int i = 0; i < levelSize; ++i) entryFromBelowSecond[first][i] = infinityValue;

    for (int road = 0; road < roadAmount; ++road) {
      int source = roadFirst[road];
      int target = roadSecond[road];
      if (townAltitude[source] < levelValue && townAltitude[target] == levelValue) {
        int slot = levelSlot[target];
        int cost = roadLeastCost[source][target];
        for (int second = 0; second < townCount; ++second) {
          int base = currentTable[source][second];
          if (base >= infinityValue) continue;
          int candidate = base + cost;
          if (candidate < entryFromBelowFirst[second][slot]) entryFromBelowFirst[second][slot] = candidate;
        }
      } else if (townAltitude[source] == levelValue && townAltitude[target] < levelValue) {
        int slot = levelSlot[source];
        int cost = roadLeastCost[source][target];
        for (int first = 0; first < townCount; ++first) {
          int base = currentTable[first][target];
          if (base >= infinityValue) continue;
          int candidate = base + cost;
          if (candidate < entryFromBelowSecond[first][slot]) entryFromBelowSecond[first][slot] = candidate;
        }
      }
    }

    for (int second = 0; second < townCount; ++second) {
      bool reachable = false;
      for (int i = 0; i < levelSize; ++i) {
        levelDone[i] = false;
        if (entryFromBelowFirst[second][i] >= infinityValue) {
          levelDistance[i] = infinityValue;
          continue;
        }
        levelDistance[i] = entryFromBelowFirst[second][i] + levelFee[i];
        reachable = true;
      }
      if (!reachable) continue;
      for (int step = 0; step < levelSize; ++step) {
        int best = -1;
        for (int i = 0; i < levelSize; ++i)
          if (!levelDone[i] && (best < 0 || levelDistance[i] < levelDistance[best])) best = i;
        if (best < 0 || levelDistance[best] >= infinityValue) break;
        levelDone[best] = true;
        for (int j = 0; j < levelSize; ++j) {
          int cost = levelMoveOut[best][j];
          if (cost >= infinityValue) continue;
          int candidate = levelDistance[best] + cost + levelFee[j];
          if (candidate < levelDistance[j]) levelDistance[j] = candidate;
        }
      }
      for (int i = 0; i < levelSize; ++i) {
        int town = levelTowns[i];
        if (levelDistance[i] < nextTable[town][second]) nextTable[town][second] = levelDistance[i];
      }
    }

    for (int first = 0; first < townCount; ++first) {
      bool reachable = false;
      for (int i = 0; i < levelSize; ++i) {
        levelDone[i] = false;
        if (entryFromBelowSecond[first][i] >= infinityValue) {
          levelDistance[i] = infinityValue;
          continue;
        }
        levelDistance[i] = entryFromBelowSecond[first][i] + levelFee[i];
        reachable = true;
      }
      if (!reachable) continue;
      for (int step = 0; step < levelSize; ++step) {
        int best = -1;
        for (int i = 0; i < levelSize; ++i)
          if (!levelDone[i] && (best < 0 || levelDistance[i] < levelDistance[best])) best = i;
        if (best < 0 || levelDistance[best] >= infinityValue) break;
        levelDone[best] = true;
        for (int j = 0; j < levelSize; ++j) {
          int cost = levelMoveBack[best][j];
          if (cost >= infinityValue) continue;
          int candidate = levelDistance[best] + cost + levelFee[j];
          if (candidate < levelDistance[j]) levelDistance[j] = candidate;
        }
      }
      for (int i = 0; i < levelSize; ++i) {
        int town = levelTowns[i];
        if (levelDistance[i] < nextTable[first][town]) nextTable[first][town] = levelDistance[i];
      }
    }

    for (int i = 0; i < levelSize; ++i) {
      entryUsedFirst[i] = false;
      entryUsedSecond[i] = false;
      for (int j = 0; j < levelSize; ++j) jointEntryCost[i][j] = infinityValue;
    }
    for (int second = 0; second < townCount; ++second)
      for (int i = 0; i < levelSize; ++i) {
        int base = entryFromBelowFirst[second][i];
        if (base >= infinityValue) continue;
        for (int j = 0; j < levelSize; ++j) {
          int step = roadLeastCost[levelTowns[j]][second];
          if (step >= infinityValue) continue;
          int candidate = base + step;
          if (candidate < jointEntryCost[i][j]) jointEntryCost[i][j] = candidate;
        }
      }

    int offsetValue = infinityValue;
    int maskCount = 1 << levelSize;
    for (int i = 0; i < levelSize; ++i)
      for (int j = 0; j < levelSize; ++j) {
        if (jointEntryCost[i][j] >= infinityValue) continue;
        int seed = jointEntryCost[i][j] + levelFee[i] + (i == j ? 0 : levelFee[j]);
        jointEntryCost[i][j] = seed;
        entryUsedFirst[i] = true;
        entryUsedSecond[j] = true;
        if (seed < offsetValue) offsetValue = seed;
      }

    if (offsetValue < infinityValue) {
      for (int i = 0; i < levelSize; ++i) {
        for (int j = 0; j < levelSize; ++j) {
          entryReachFirst[i][j] = false;
          entryReachBack[i][j] = false;
        }
        if (entryUsedFirst[i]) markReachableFrom(i, levelSize, levelMoveOut, entryReachFirst[i]);
        if (entryUsedSecond[i]) markReachableFrom(i, levelSize, levelMoveBack, entryReachBack[i]);
      }
      for (int index = 0; index < levelSize * levelSize; ++index) reachPair[index] = false;
      for (int i = 0; i < levelSize; ++i)
        for (int j = 0; j < levelSize; ++j) {
          if (jointEntryCost[i][j] >= infinityValue) continue;
          for (int firstTarget = 0; firstTarget < levelSize; ++firstTarget) {
            if (!entryReachFirst[i][firstTarget]) continue;
            for (int secondTarget = 0; secondTarget < levelSize; ++secondTarget)
              if (entryReachBack[j][secondTarget])
                reachPair[firstTarget * levelSize + secondTarget] = true;
          }
        }
      int targetPairCount = 0;
      for (int index = 0; index < levelSize * levelSize; ++index) {
        pairSettled[index] = false;
        if (reachPair[index]) ++targetPairCount;
      }
      resetMaskSearch();
      for (int i = 0; i < levelSize; ++i)
        for (int j = 0; j < levelSize; ++j) {
          if (jointEntryCost[i][j] >= infinityValue) continue;
          int state = (i * levelSize + j) * maskCount + ((1 << i) | (1 << j));
          relaxMaskState(state, jointEntryCost[i][j] - offsetValue);
        }
      int settledPairCount = 0;
      while (heapLength > 0) {
        int state = heapRemoveTop();
        int mask = state % maskCount;
        int pairIndex = state / maskCount;
        int firstSlot = pairIndex / levelSize;
        int secondSlot = pairIndex % levelSize;
        int cost = maskDistance[state] + offsetValue;
        int firstTown = levelTowns[firstSlot];
        int secondTown = levelTowns[secondSlot];
        if (!pairSettled[pairIndex]) {
          pairSettled[pairIndex] = true;
          ++settledPairCount;
        }
        if (cost < nextTable[firstTown][secondTown]) nextTable[firstTown][secondTown] = cost;
        if (settledPairCount >= targetPairCount) break;
        for (int target = 0; target < levelSize; ++target) {
          int step = levelMoveOut[firstSlot][target];
          if (step < infinityValue) {
            int extra = step + (((mask >> target) & 1) ? 0 : levelFee[target]);
            int nextMask = mask | (1 << target);
            int nextState = (target * levelSize + secondSlot) * maskCount + nextMask;
            relaxMaskState(nextState, maskDistance[state] + extra);
          }
          step = levelMoveBack[secondSlot][target];
          if (step < infinityValue) {
            int extra = step + (((mask >> target) & 1) ? 0 : levelFee[target]);
            int nextMask = mask | (1 << target);
            int nextState = (firstSlot * levelSize + target) * maskCount + nextMask;
            relaxMaskState(nextState, maskDistance[state] + extra);
          }
        }
      }
    }

    int (*swapTable)[maxTownCount] = currentTable;
    currentTable = nextTable;
    nextTable = swapTable;
  }

  int answer = currentTable[townCount - 1][townCount - 1];
  if (answer >= infinityValue) return -1;
  return answer;
}

}

int main() {
  for (int state = 0; state < maxMaskStates; ++state) maskDistance[state] = infinityValue;
  while (true) {
    int towns = readInteger();
    int roads = readInteger();
    if (towns <= 0 || roads < 0) break;
    townCount = towns;
    roadAmount = 0;
    for (int first = 0; first < townCount; ++first) {
      visaFee[first] = 0;
      townAltitude[first] = 0;
      for (int second = 0; second < townCount; ++second) roadLeastCost[first][second] = infinityValue;
    }
    townAltitude[townCount - 1] = 1000;
    for (int town = 1; town < townCount - 1; ++town) {
      visaFee[town] = readInteger();
      townAltitude[town] = readInteger();
    }
    for (int road = 0; road < roads; ++road) {
      int first = readInteger() - 1;
      int second = readInteger() - 1;
      int cost = readInteger();
      if (first == second) continue;
      roadFirst[roadAmount] = first;
      roadSecond[roadAmount] = second;
      ++roadAmount;
      if (cost < roadLeastCost[first][second]) roadLeastCost[first][second] = cost;
    }
    writeInteger(solveDataset());
  }
  flushOutput();
  return 0;
}
