# ENEMY — Eliminate The Enemies (SPOJ)

<https://www.spoj.com/problems/ENEMY/>

## Problem

A grid holds open cells and wall cells. Count the routes that walk through every open cell exactly once, moving one step up, down, left or right at a time; a route is a starting cell plus a visiting order, so each journey and its reverse are two routes. Print the count modulo 1000000007.

Each case gives the row count m and the column count n, then m rows of n characters, where a dot is open and an asterisk is a wall. The pair 0 0 ends the input. Print one answer per case.

| item | bound |
|---|---|
| rows m | up to 100 |
| columns n | up to 7 |
| test cases | up to 50 |
| judge limit | 100 ms, 1536 MB |

Sample input:

```
3 3
...
.*.
...
3 7
...*...
.*.*.*.
.......
3 3
***
*.*
***
0 0
```

Sample output:

```
16
8
1
```

The first grid is a ring of eight open cells, so its 16 routes are the eight ways to drop one ring edge, each counted in two directions.

## Idea

Sweep the grid like a zipper closing one cell at a time, and remember only the loose route ends that cross the frontier. That is profile dynamic programming: the frontier is a contour of n + 1 columns, and each column slot carries the label of the chain that crosses it.

One cell offers at most four edge choices, so each state costs O(1) work, and the number of live states stays in the low thousands for seven columns. Enumerating whole routes instead grows exponentially in the number of open cells.

Two bookkeeping tricks keep the constant small. Every distinct contour shape gets a dense integer id, so the live tables are plain arrays rather than hash maps. Every (cell shape, state) step is computed once and cached, so the hundred rows of a tall grid and the repeated shapes of later cases reuse it. The result is one array read per successor instead of a hash lookup and a label rewrite.

## Why It Works

1. A route through every open cell is a path that touches each open cell once, so each open cell has path degree one or two, except a lone open cell which has degree zero.
2. The contour stores one plug per column, holding the component label of an open edge that crosses it.
3. Equal labels at two contour positions mean the same chain, so joining them would close a cycle and is rejected.
4. A marker records a chain whose far end already stopped inside the processed region. Two marker slots exist because a finished path has two ends, so at most two such chains can coexist.
5. At the end, a state with no plugs and no markers is one completed undirected path, and the doubling turns it into the two travel directions.
6. A step depends only on the state and four shape flags: wall cell, right cell open, down cell open, and last open cell. Labels are renumbered by first appearance, so equal shapes share one key and one cached step.

| term | meaning |
|---|---|
| `canonicalKey` | compact state key with labels numbered by first appearance |
| `stateId` | dense number of one contour state |
| `blocks` | cached successor list of one (cell shape, state) pair |
| `currentWays` | counts for the states alive at the current cell |
| `followingWays` | counts after the cell step |

The two marker slots keep partial chains distinct until they merge. The cache stores successors only, because every edge choice has weight one.

A trace of the 2 by 2 grid, produced by the generator script:

| stage | live states | total ways |
|---|---|---|
| start | 1 | 1 |
| cell (0,1) | 3 | 3 |
| cell (0,2) | 4 | 4 |
| row 0 shift | 4 | 4 |
| cell (1,1) | 4 | 5 |
| cell (1,2) | 1 | 4 |
| row 1 shift | 1 | 4 |
| answer | 1 | 4 undirected, 8 directed |

The live-state count never exceeds the number of legal contour patterns, a few thousand for seven columns.

## Code

**State encoding.** One 64-bit key holds eight column labels and two markers, four bits each.

```cpp
inline long long putSlot(long long key, int slotIndex, long long label) {
  int shift = 4 * slotIndex;
  return (key & ~(15LL << shift)) | (label << shift);
}

inline int markerCount(long long key) {
  int count = 0;
  if (((key >> 32) & 15) != 0) count += 1;
  if (((key >> 36) & 15) != 0) count += 1;
  return count;
}

inline bool markerPresent(long long key, long long label) {
  return ((key >> 32) & 15) == label || ((key >> 36) & 15) == label;
}

inline long long addMarker(long long key, long long label) {
  if (((key >> 32) & 15) == 0) return key | (label << 32);
  if (((key >> 36) & 15) == 0) return key | (label << 36);
  return key;
}

inline long long removeMarker(long long key, long long label) {
  long long first = (key >> 32) & 15;
  long long second = (key >> 36) & 15;
  if (first == label) return (key & ~(15LL << 32)) | (second << 32);
  if (second == label) return key & ~(15LL << 36);
  return key;
}

inline long long canonicalKey(long long key) {
  long long labelMap = 0;
  int nextLabel = 0;
  long long normalized = 0;
  long long scanKey = key;
  for (int slotIndex = 0; slotIndex <= 7; ++slotIndex) {
    long long label = scanKey & 15;
    scanKey >>= 4;
    if (label != 0) {
      int mapped = (int)((labelMap >> (4 * label)) & 15);
      if (mapped == 0) {
        ++nextLabel;
        mapped = nextLabel;
        labelMap |= (long long)mapped << (4 * label);
      }
      normalized |= (long long)mapped << (4 * slotIndex);
    }
  }
  int firstOut = 0;
  int secondOut = 0;
  long long markerOne = (key >> 32) & 15;
  if (markerOne != 0) firstOut = (int)((labelMap >> (4 * markerOne)) & 15);
  long long markerTwo = (key >> 36) & 15;
  if (markerTwo != 0) {
    int mapped = (int)((labelMap >> (4 * markerTwo)) & 15);
    if (mapped != firstOut) secondOut = mapped;
  }
  if (firstOut > secondOut) {
    int held = firstOut;
    firstOut = secondOut;
    secondOut = held;
  }
  return normalized | ((long long)firstOut << 32) | ((long long)secondOut << 36);
}
```

Reading and clearing a label is a shift and a mask, never a division. Relabeling walks the key once and maps labels through a 64-bit register. The markers are compacted and sorted, so the same shape always yields the same key.

**Cell steps.** A wall cell passes only states with two empty plugs; an open cell branches over its free edges.

```cpp
inline int nextStates(long long key, int columnIndex, bool rightAvailable,
                      bool downAvailable, bool blocked, bool isLastFree,
                      long long* outKeys) {
  int leftShift = 4 * (columnIndex - 1);
  int upShift = 4 * columnIndex;
  long long leftUpMask = ~((15LL << leftShift) | (15LL << upShift));
  long long upPlug = (key >> upShift) & 15;
  long long leftPlug = (key >> leftShift) & 15;
  if (blocked) {
    if (leftPlug == 0 && upPlug == 0) {
      outKeys[0] = key;
      return 1;
    }
    return 0;
  }
  if (upPlug != 0 && upPlug == leftPlug) return 0;
  long long workKey = key & leftUpMask;
  int count = 0;
  if (upPlug == 0 && leftPlug == 0) {
    if (rightAvailable && downAvailable) {
      outKeys[count] = canonicalKey(putSlot(putSlot(workKey, columnIndex - 1, FRESH_LABEL),
                                            columnIndex, FRESH_LABEL));
      ++count;
    }
    if (rightAvailable && markerCount(key) < 2) {
      outKeys[count] = canonicalKey(addMarker(putSlot(workKey, columnIndex, FRESH_LABEL),
                                              FRESH_LABEL));
      ++count;
    }
    if (downAvailable && markerCount(key) < 2) {
      outKeys[count] = canonicalKey(addMarker(putSlot(workKey, columnIndex - 1, FRESH_LABEL),
                                              FRESH_LABEL));
      ++count;
    }
  } else if (upPlug == 0 || leftPlug == 0) {
    long long plugLabel = upPlug != 0 ? upPlug : leftPlug;
    if (downAvailable) {
      outKeys[count] = canonicalKey(putSlot(workKey, columnIndex - 1, plugLabel));
      ++count;
    }
    if (rightAvailable) {
      outKeys[count] = canonicalKey(putSlot(workKey, columnIndex, plugLabel));
      ++count;
    }
    if (markerPresent(key, plugLabel)) {
      long long clearedKey = removeMarker(workKey, plugLabel);
      if (isLastFree && (workKey & SLOT_FIELD_MASK) == 0 && markerCount(clearedKey) == 0) {
        outKeys[count] = canonicalKey(clearedKey);
        ++count;
      }
    } else if (markerCount(key) < 2) {
      outKeys[count] = canonicalKey(addMarker(workKey, plugLabel));
      ++count;
    }
  } else {
    long long rebuilt = 0;
    long long scanKey = workKey;
    for (int slotIndex = 0; slotIndex <= 7; ++slotIndex) {
      long long label = scanKey & 15;
      long long mapped = label == leftPlug ? upPlug : label;
      rebuilt |= mapped << (4 * slotIndex);
      scanKey >>= 4;
    }
    long long candidateSlots = rebuilt | (workKey & MARKER_FIELD_MASK);
    if (markerPresent(key, upPlug) && markerPresent(key, leftPlug)) {
      if (isLastFree && (candidateSlots & SLOT_FIELD_MASK) == 0) {
        outKeys[count] = canonicalKey(candidateSlots & SLOT_FIELD_MASK);
        ++count;
      }
    } else {
      long long candidateMarkers = candidateSlots & MARKER_FIELD_MASK;
      if (((candidateMarkers >> 32) & 15) == leftPlug) {
        candidateMarkers = (candidateMarkers & ~(15LL << 32)) | (upPlug << 32);
      }
      if (((candidateMarkers >> 36) & 15) == leftPlug) {
        candidateMarkers = (candidateMarkers & ~(15LL << 36)) | (upPlug << 36);
      }
      outKeys[count] = canonicalKey((candidateSlots & SLOT_FIELD_MASK) | candidateMarkers);
      ++count;
    }
  }
  return count;
}
```

Equal incoming labels are rejected because they would close a cycle. A label of 15 means fresh, and the relabeling turns it into the next free label. A chain may stop on its own cell, and the merge of two markers completes a path.

**State numbers and the step cache.** Each key gets a dense number, and each (shape, state) pair keeps its successor list.

```cpp
inline int initialStateHash(long long key) {
  return (int)(((unsigned long long)key * 0x9E3779B97F4A7C15ULL) >> (64 - ID_HASH_BITS));
}

void reserveBlock(TransitionBlock& block, int needed) {
  if (block.capacity >= needed) return;
  int grown = block.capacity == 0 ? 1024 : block.capacity;
  while (grown < needed) grown *= 2;
  int* fresh = new int[grown];
  if (block.length > 0) std::memcpy(fresh, block.entries, block.length * sizeof(int));
  delete[] block.entries;
  block.entries = fresh;
  block.capacity = grown;
}

void appendSlots(TransitionBlock& block) {
  reserveBlock(block, block.length + TRANSITION_STRIDE);
  for (int slotIndex = 0; slotIndex < TRANSITION_STRIDE; ++slotIndex) {
    block.entries[block.length + slotIndex] = -1;
  }
  block.length += TRANSITION_STRIDE;
}

int internState(long long key) {
  int slotIndex = initialStateHash(key);
  while (true) {
    long long storedKey = solver.hashKeys[slotIndex];
    if (storedKey == key) return solver.hashIds[slotIndex];
    if (storedKey == EMPTY_KEY) {
      int stateId = solver.stateCount++;
      solver.hashKeys[slotIndex] = key;
      solver.hashIds[slotIndex] = stateId;
      solver.stateKeys[stateId] = key;
      solver.waysTableA[stateId] = 0;
      solver.waysTableB[stateId] = 0;
      solver.touchStamp[stateId] = -1;
      solver.shiftTargets[stateId] = -1;
      solver.xferStamp[stateId] = -1;
      for (int activeIndex = 0; activeIndex < solver.materializedCount; ++activeIndex) {
        appendSlots(solver.blocks[solver.materializedContexts[activeIndex]]);
      }
      return stateId;
    }
    slotIndex = (slotIndex + 1) & ID_HASH_MASK;
  }
}

void materializeContext(int context) {
  if (solver.blocks[context].length > 0) return;
  int blockLength = solver.stateCount * TRANSITION_STRIDE;
  reserveBlock(solver.blocks[context], blockLength);
  for (int blockIndex = 0; blockIndex < blockLength; ++blockIndex) {
    solver.blocks[context].entries[blockIndex] = -1;
  }
  solver.blocks[context].length = blockLength;
  solver.materializedContexts[solver.materializedCount++] = context;
}

int transitionOffset(int context, int stateId) {
  int blockStart = stateId * TRANSITION_STRIDE;
  if (solver.blocks[context].entries[blockStart] >= 0) return blockStart;
  long long key = solver.stateKeys[stateId];
  int columnIndex = context & 7;
  bool rightAvailable = (context & 8) != 0;
  bool downAvailable = (context & 16) != 0;
  bool isLastFree = (context & 32) != 0;
  bool blocked = context >= 64;
  long long outKeys[4];
  int count = nextStates(key, columnIndex, rightAvailable, downAvailable, blocked,
                         isLastFree, outKeys);
  for (int outIndex = 0; outIndex < count; ++outIndex) {
    int targetId = internState(outKeys[outIndex]);
    solver.blocks[context].entries[blockStart + 1 + outIndex] = targetId;
  }
  solver.blocks[context].entries[blockStart] = count;
  return blockStart;
}

int shiftTarget(int stateId) {
  int result = solver.shiftTargets[stateId];
  if (result >= 0) return result;
  long long key = solver.stateKeys[stateId];
  long long shiftedKey = (((key & SLOT_FIELD_MASK) << 4) & SLOT_FIELD_MASK) |
                         (key & MARKER_FIELD_MASK);
  result = internState(canonicalKey(shiftedKey));
  solver.shiftTargets[stateId] = result;
  return result;
}
```

The hash is the golden-ratio multiply and a high-bit shift, so no key needs a division. A block holds a count followed by up to four successor numbers. The shift to the next row is cached too, because it depends only on the state.

**Sweep and answer.** The cell loop reads one state, follows its cached successors, and accumulates counts modulo the prime.

```cpp
inline void expandState(int stateId, int ways) {
  if (solver.touchStamp[stateId] != solver.generation) {
    solver.touchStamp[stateId] = solver.generation;
    solver.followingWays[stateId] = ways;
    solver.followingIds[solver.followingLength++] = stateId;
  } else {
    int total = solver.followingWays[stateId] + ways;
    if (total >= MODULO) total -= MODULO;
    solver.followingWays[stateId] = total;
  }
}

inline void pushXfer(int stateId, int ways) {
  if (solver.xferStamp[stateId] != solver.xferGeneration) {
    solver.xferStamp[stateId] = solver.xferGeneration;
    solver.xferFollowingWays[stateId] = ways;
    solver.xferFollowingIds[solver.xferFollowingLength++] = stateId;
  } else {
    int total = solver.xferFollowingWays[stateId] + ways;
    if (total >= MODULO) total -= MODULO;
    solver.xferFollowingWays[stateId] = total;
  }
}

inline void swapXfer() {
  int* heldWays = solver.xferWays;
  solver.xferWays = solver.xferFollowingWays;
  solver.xferFollowingWays = heldWays;
  int* heldIds = solver.xferIds;
  solver.xferIds = solver.xferFollowingIds;
  solver.xferFollowingIds = heldIds;
  solver.xferLength = solver.xferFollowingLength;
  solver.xferFollowingLength = 0;
}

int buildRowTransfer(int rowKey, int startId) {
  RowTransfer& transfer = rowTransfers[rowKey];
  if (startId < (int)transfer.start.size() && transfer.start[startId] >= 0) {
    return transfer.start[startId];
  }
  int columnCount = rowKey & 7;
  int obstacleMask = rowKey >> 3;
  ++solver.xferGeneration;
  solver.xferLength = 0;
  solver.xferWays[startId] = 1;
  solver.xferStamp[startId] = solver.xferGeneration;
  solver.xferIds[solver.xferLength++] = startId;
  for (int columnIndex = 1; columnIndex <= columnCount; ++columnIndex) {
    int context;
    if ((obstacleMask >> (columnIndex - 1)) & 1) {
      context = 64 + columnIndex;
    } else {
      context = columnIndex + 16;
      if (columnIndex < columnCount) context += 8;
    }
    materializeContext(context);
    ++solver.xferGeneration;
    solver.xferFollowingLength = 0;
    int* block = solver.blocks[context].entries;
    for (int activeIndex = 0; activeIndex < solver.xferLength; ++activeIndex) {
      int stateId = solver.xferIds[activeIndex];
      int ways = solver.xferWays[stateId];
      int blockStart = stateId * TRANSITION_STRIDE;
      if (block[blockStart] < 0) {
        blockStart = transitionOffset(context, stateId);
        block = solver.blocks[context].entries;
      }
      int count = block[blockStart];
      for (int outIndex = 1; outIndex <= count; ++outIndex) {
        pushXfer(block[blockStart + outIndex], ways);
      }
    }
    swapXfer();
  }
  ++solver.xferGeneration;
  solver.xferFollowingLength = 0;
  for (int activeIndex = 0; activeIndex < solver.xferLength; ++activeIndex) {
    int stateId = solver.xferIds[activeIndex];
    pushXfer(shiftTarget(stateId), solver.xferWays[stateId]);
  }
  swapXfer();
  if ((int)transfer.start.size() < solver.stateCount) {
    transfer.start.resize(solver.stateCount, -1);
  }
  int offset = (int)transfer.data.size();
  transfer.data.push_back(solver.xferLength);
  for (int activeIndex = 0; activeIndex < solver.xferLength; ++activeIndex) {
    int stateId = solver.xferIds[activeIndex];
    transfer.data.push_back(stateId);
    transfer.data.push_back(solver.xferWays[stateId]);
  }
  transfer.start[startId] = offset;
  return offset;
}
```

```cpp
void applyRowTransfer(int rowKey) {
  ++solver.generation;
  solver.followingLength = 0;
  for (int activeIndex = 0; activeIndex < solver.currentLength; ++activeIndex) {
    int stateId = solver.currentIds[activeIndex];
    int ways = solver.currentWays[stateId];
    int offset = buildRowTransfer(rowKey, stateId);
    const std::vector<int>& data = rowTransfers[rowKey].data;
    int count = data[offset];
    for (int entryIndex = 1; entryIndex <= count; ++entryIndex) {
      int targetId = data[offset + 2 * entryIndex - 1];
      int coefficient = data[offset + 2 * entryIndex];
      int product = (int)((long long)ways * coefficient % MODULO);
      expandState(targetId, product);
    }
  }
  int* heldWays = solver.currentWays;
  solver.currentWays = solver.followingWays;
  solver.followingWays = heldWays;
  int* heldIds = solver.currentIds;
  solver.currentIds = solver.followingIds;
  solver.followingIds = heldIds;
  solver.currentLength = solver.followingLength;
}

void advanceCell(int context) {
  materializeContext(context);
  ++solver.generation;
  solver.followingLength = 0;
  int* activeBlock = solver.blocks[context].entries;
  for (int activeIndex = 0; activeIndex < solver.currentLength; ++activeIndex) {
    int stateId = solver.currentIds[activeIndex];
    int ways = solver.currentWays[stateId];
    int blockStart = stateId * TRANSITION_STRIDE;
    if (activeBlock[blockStart] < 0) {
      blockStart = transitionOffset(context, stateId);
      activeBlock = solver.blocks[context].entries;
    }
    int count = activeBlock[blockStart];
    for (int outIndex = 1; outIndex <= count; ++outIndex) {
      expandState(activeBlock[blockStart + outIndex], ways);
    }
  }
  int* heldWays = solver.currentWays;
  solver.currentWays = solver.followingWays;
  solver.followingWays = heldWays;
  int* heldIds = solver.currentIds;
  solver.currentIds = solver.followingIds;
  solver.followingIds = heldIds;
  solver.currentLength = solver.followingLength;
}

void advanceShift() {
  ++solver.generation;
  solver.followingLength = 0;
  for (int activeIndex = 0; activeIndex < solver.currentLength; ++activeIndex) {
    int stateId = solver.currentIds[activeIndex];
    expandState(shiftTarget(stateId), solver.currentWays[stateId]);
  }
  int* heldWays = solver.currentWays;
  solver.currentWays = solver.followingWays;
  solver.followingWays = heldWays;
  int* heldIds = solver.currentIds;
  solver.currentIds = solver.followingIds;
  solver.followingIds = heldIds;
  solver.currentLength = solver.followingLength;
}

int countRoutes(int rowCount, int columnCount) {
  for (int rowIndex = 0; rowIndex < rowCount; ++rowIndex) {
    rowPrefix[rowIndex][0] = 0;
    for (int columnIndex = 0; columnIndex < columnCount; ++columnIndex) {
      rowPrefix[rowIndex][columnIndex + 1] = rowPrefix[rowIndex][columnIndex] +
                                             (grid[rowIndex][columnIndex] == '.' ? 1 : 0);
    }
    rowsBefore[rowIndex + 1] = rowsBefore[rowIndex] + rowPrefix[rowIndex][columnCount];
  }
  int totalFree = rowsBefore[rowCount];
  if (totalFree == 0) return 0;
  if (totalFree == 1) return 1;
  int lastOpenRow = rowCount - 1;
  while (rowPrefix[lastOpenRow][columnCount] == 0) --lastOpenRow;
  solver.currentLength = 0;
  int startId = internState(0);
  solver.currentIds[solver.currentLength++] = startId;
  solver.currentWays[startId] = 1;
  for (int rowIndex = 0; rowIndex < lastOpenRow; ++rowIndex) {
    int obstacleMask = 0;
    for (int columnIndex = 0; columnIndex < columnCount; ++columnIndex) {
      if (grid[rowIndex][columnIndex] == '*') obstacleMask |= 1 << columnIndex;
    }
    applyRowTransfer((obstacleMask << 3) | columnCount);
  }
  for (int columnIndex = 1; columnIndex <= columnCount; ++columnIndex) {
    int processedBefore = rowsBefore[lastOpenRow] + rowPrefix[lastOpenRow][columnIndex - 1];
    bool isLastFree = totalFree - processedBefore - 1 == 0;
    bool rightAvailable = columnIndex < columnCount &&
                          grid[lastOpenRow][columnIndex] == '.';
    bool downAvailable = lastOpenRow + 1 < rowCount &&
                         grid[lastOpenRow + 1][columnIndex - 1] == '.';
    bool blockedCell = grid[lastOpenRow][columnIndex - 1] == '*';
    int context = 0;
    if (blockedCell) {
      context = 64 + columnIndex;
    } else {
      context = columnIndex;
      if (rightAvailable) context += 8;
      if (downAvailable) context += 16;
      if (isLastFree) context += 32;
    }
    advanceCell(context);
  }
  advanceShift();
  int answer = 0;
  for (int activeIndex = 0; activeIndex < solver.currentLength; ++activeIndex) {
    int stateId = solver.currentIds[activeIndex];
    if (solver.stateKeys[stateId] == 0) answer = solver.currentWays[stateId];
  }
  return (int)(((long long)answer * 2) % MODULO);
}
```

A generation stamp marks which counts are live, so no table is cleared between cells. The two count arrays swap instead of copying. The final zero state is doubled for the two travel directions. The row transfer is built once per (wall pattern, column count) pair and replayed for every row of that shape.

**Input and buffered output.** A digit scanner reads the whole stream, and one block buffer holds the answers.

```cpp
void readInput() {
  while (true) {
    int available = (int)(sizeof(inputData) - inputLength);
    if (available <= 0) break;
    std::size_t got = std::fread(inputData + inputLength, 1, READ_CHUNK_BYTES, stdin);
    if (got == 0) break;
    inputLength += (int)got;
  }
}

int scanPos = 0;

int nextInt() {
  while (scanPos < inputLength) {
    char symbol = inputData[scanPos];
    if (symbol >= '0' && symbol <= '9') break;
    ++scanPos;
  }
  int value = 0;
  while (scanPos < inputLength) {
    char symbol = inputData[scanPos];
    if (symbol < '0' || symbol > '9') break;
    value = value * 10 + (symbol - 48);
    ++scanPos;
  }
  return value;
}

void nextToken(char* target, int room) {
  while (scanPos < inputLength && inputData[scanPos] <= ' ') ++scanPos;
  int written = 0;
  while (scanPos < inputLength && inputData[scanPos] > ' ') {
    if (written < room) target[written++] = inputData[scanPos];
    ++scanPos;
  }
  while (written < room) target[written++] = '*';
  target[room] = '\0';
}

void flushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputBuffer, 1, outputLength, stdout);
    outputLength = 0;
  }
}

void appendNumber(int value) {
  char digits[12];
  int digitCount = 0;
  if (value == 0) {
    digits[digitCount++] = '0';
  } else {
    while (value > 0) {
      digits[digitCount++] = (char)('0' + value % 10);
      value /= 10;
    }
  }
  if (outputLength + digitCount + 2 > FLUSH_BLOCK_BYTES) flushOutput();
  while (digitCount > 0) outputBuffer[outputLength++] = digits[--digitCount];
  outputBuffer[outputLength++] = '\n';
}
```

Grid rows are tokens of dots and asterisks. The scanner skips any non-digit byte, so blank lines, CRLF endings and spare spaces cost nothing.

**Driver.** Cases are read until the zero pair.

```cpp
int main() {
  readInput();
  std::memset(solver.hashKeys, 0xFF, sizeof(solver.hashKeys));
  while (true) {
    int rowCount = nextInt();
    int columnCount = nextInt();
    if (rowCount == 0 && columnCount == 0) break;
    for (int rowIndex = 0; rowIndex < rowCount; ++rowIndex) {
      nextToken(grid[rowIndex], columnCount);
    }
    appendNumber(countRoutes(rowCount, columnCount));
  }
  flushOutput();
  return 0;
}
```

## Complexity

The frontier width keeps both the state count and the cache small.

| phase | time | space |
|---|---|---|
| input read | one pass over the whole stream | one fixed input buffer |
| cell sweep | one cached step per live state per cell | two count arrays |
| cache build | one build per (cell shape, state) pair | one block per pair |
| row shift | one cached step per live state per row | one count array |
| output | one buffered number per case | one 128 KiB block buffer |

| measure | Big O |
|---|---|
| time | O(m * n * S) per case, with S live states and a one-time cache build of O(C * U) |
| space | O(S + C * U), with C at most 63 cell shapes and U the states ever seen |

S stays in the low thousands and C is small, so one cell costs one array read per successor. Trying every route from every start is exponential in the number of open cells. Sweep the grid once, reuse every step, and multiply the completed count by two.
