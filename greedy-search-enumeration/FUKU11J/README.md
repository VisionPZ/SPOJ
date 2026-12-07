# FUKU11J — Round Trip (SPOJ)

<https://www.spoj.com/problems/FUKU11J/>

## Problem

A trip starts at town `1`, reaches town `n`, and comes back to town `1`. Roads on the outward leg never descend in altitude. Roads on the return leg never ascend. Every town charges a visa fee on its first visit, and towns `1` and `n` charge nothing. Report the least road cost plus fee cost, or `-1` when no trip exists.

The same problem in one line: reverse the return leg, then pick two paths from `1` to `n` whose altitude never drops, and pay each used town's fee once.

Input holds many datasets. Each dataset starts with `n` and `m`, continues with `n-2` lines of `fee altitude` for towns `2` through `n-1`, and ends with `m` lines of `from to cost`. The line `0 0` stops the input. Print one answer per dataset.

| item | bound |
|---|---|
| towns `n` | 2 to 50 |
| roads `m` | 0 to `n(n-1)` |
| fee | 1 to 1000 |
| altitude | 1 to 999 |
| towns per altitude | at most 10 |
| road cost | 1 to 1000 |
| judge limit | 100 ms, 1536 MB |

Town `1` sits at altitude `0`. Town `n` sits at altitude `1000`.

Sample input:

```
3 6
3 1
1 2 1
2 3 1
3 2 1
2 1 1
1 3 4
3 1 4
3 6
5 1
1 2 1
2 3 1
3 2 1
2 1 1
1 3 4
3 1 4
4 5
3 1
3 1
1 2 5
2 3 5
3 4 5
4 2 5
3 1 5
2 1
2 1 1
0 0
```

Sample output:

```
7
8
36
-1
```

## Idea

One dataset costs `O(n² + n·m + Σ k²·2^k)` time and `O(n² + k²·2^k)` space, where `k` is the size of one altitude group. The cap of ten towns per altitude bounds the largest group search at 100 x 1024 states.

Reverse the return leg, so both legs climb from town `1` to town `n`. Sort the distinct altitudes and handle the groups from the lowest to the highest.

The state is a pair of towns: the last town the outward leg reached and the last town the return leg reached. Every fee at a lower altitude is settled already, so the state needs no other history.

Inside one altitude group both legs make short walks. A leg stays in the group until it leaves for a higher altitude. A group holds at most ten towns, so a ten-bit mask records which towns of the group paid their fee. A town used by both legs then costs one fee.

For each group the code runs a small shortest search over a town pair plus the `mask`. Entries come from roads that climb into the group. Three cases cover the moves: only the outward leg enters, only the return leg enters, or both enter.

Script totals for the sample:

| case | outward leg | outward roads | return leg | return roads | fees | total |
|---|---|---|---|---|---|---|
| 1 | `1-2-3` | 2 | `3-2-1` | 2 | 3 | 7 |
| 2 | `1-3` | 4 | `3-1` | 4 | 0 | 8 |
| 3 | `1-2-3-4` | 15 | `4-2-3-1` | 15 | 6 | 36 |

The fourth case has no road back into town `1`, so it prints `-1`.

## Why It Works

1. Reversing the return leg turns both legs into paths with nondecreasing altitude.
2. A path with nondecreasing altitude visits each altitude group in one block, so a group is entered and left once.
3. The state pair keeps the two positions while every group below the pair is finished.
4. A higher group cannot change a lower group, so the split is safe.
5. A town used by both legs sits in the mask of its group, and the mask pays its fee on the first visit.
6. The group search seeds every pair of entering roads with the two entry fees paid.
7. States leave the heap in nondecreasing cost order, so the first state for a town pair carries the cheapest fee combination for that pair.
8. The search stops once every reachable town pair holds a settled value, and later states cannot improve the table.
9. The answer is the table entry where both legs stand on town `n`.

## Code

**Reading.** One 64 KiB chunk feeds a hand scanner.

```cpp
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
```

The scanner skips every non-digit byte, so spaces, tabs, carriage returns and blank lines cost nothing extra.

**Writing.** Answers collect in a 128 KiB block.

```cpp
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
```

Each answer is a decimal number and a newline.

**Dataset driver.** The loop clears the road table, reads fees and altitudes, reads roads, then solves.

```cpp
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
```

**Queue.** The group search uses a binary heap with a stored position per state, so an improved state moves without a duplicate entry.

```cpp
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
```

`heapInsert` places a fresh state, `heapDecrease` lifts an improved one, and `heapRemoveTop` returns the cheapest state.

**Group tables.** The towns of one altitude group get local slots, fees and move costs.

```cpp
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
```

`levelMoveOut` holds distances for the outward leg and `levelMoveBack` holds the reversed return distances.

**Entry lists.** One pass over the roads fills the two entry tables.

```cpp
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
```

A road that climbs into the group seeds the outward table. A road that leaves the group downward seeds the return table.

**One leg alone.** When only one leg enters the group, one small shortest search per position of the other leg settles the group.

```cpp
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
```

The next loop is the return leg version of the same search, with `levelMoveBack` and `entryFromBelowSecond`.

**Shared group.** When both legs enter, the code counts the town pairs that the two legs can reach, then runs the mask search.

```cpp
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
```

The heap pops the cheapest state. A settled town pair records its value and counts once.

```cpp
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
```

The search stops as soon as every reachable town pair holds a value, because the heap is ordered by cost.

## Complexity

| phase | time | space |
|---|---|---|
| input scan | one pass over the bytes | 64 KiB chunk |
| road table | `O(m)` | `n x n` costs |
| group pass | `O(n·m + Σ(n·k + k²·2^k))` | pair table and mask search |
| output | one line per dataset | 128 KiB block |

| measure | Big-O |
|---|---|
| time | `O(n² + n·m + Σ k²·2^k)` per dataset |
| space | `O(n² + k²·2^k)` |

The largest answer stays under 200000, so 32-bit integers hold every cost. The ten-town altitude cap keeps the mask at ten bits and the search table under 102400 states.
