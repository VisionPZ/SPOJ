# HRSIAM — Angry Siam (SPOJ)

<https://www.spoj.com/problems/HRSIAM/>

## Problem

The statement is the same as: given `N` difficulties and `N` angry values, score any subarray `[x, y]` by walking it left to right. When a difficulty `d` appears for the `k`-th time inside that subarray, the score grows by the product of `d` and the angry value of rank `k`. A type 1 operation asks for one range score, a type 2 operation overwrites one difficulty, and every answer prints on its own line in input order.

| item | bound |
|---|---|
| `N` | 1 to 100000 |
| `Q` | 1 to 100000 |
| difficulties | 1 to 100000 |
| angry values | 1 to 100000 |
| type 1 range | `1 <= x <= y <= N` |
| judge limit | 2000 ms, 1536 MB |

The largest score adds at most `100000 * 100000` once per position, so one answer needs 64 bits.

Sample input:

```
8
1 2 3 3 1 1 2 3
1 2 3 4 5 6 7 8
2
1 3 6
1 1 5
```

Sample output:

```
12
14
```

## Idea

Rewalking a range for every query repeats the same counting. Keep one window instead: two ends plus one time point. Consecutive queries move those three numbers a few steps, and each step changes the score with one multiplication.

A query is a point in three numbers: `leftEnd`, `rightEnd` and `timeIndex`, where the last one counts the assignments that happened before the query. Sorting the points by block keeps consecutive points near each other, so the three pointers travel little in total.

| item | meaning |
|---|---|
| `activeLeft`, `activeRight` | current window ends |
| `activeTime` | assignments already applied |
| `occurrenceCounts[d]` | how often `d` appears in the window |
| `activeScore` | score of the window |
| `leftEnd`, `rightEnd` | stored window ends of a query |
| `timeIndex` | stored time of a query |

Block width comes from `integerSquareRoot` when no assignment occurs and from `cubeRootFloor` otherwise, which matches a third coordinate of size up to `Q`. Blocks alternate direction on `rightEnd` and on `timeIndex`, so a pointer that reaches the far side of its block continues from there instead of walking back.

A small worked example uses the sample array:

| query | subarray | occurrences | arithmetic | answer |
|---|---|---|---|---|
| 3 to 6 | 3, 3, 1, 1 | 3 twice, 1 twice | 3*1 + 3*2 + 1*1 + 1*2 | 12 |
| 1 to 5 | 1, 2, 3, 3, 1 | 1 twice, 2 once, 3 twice | 1*1 + 2*1 + 3*1 + 3*2 + 1*2 | 14 |

The first row shows the walk: the first 3 uses `anger[1]`, the second 3 uses `anger[2]`, and the same rule applies to the two 1s.

## Why It Works

1. A difficulty `d` that appears `c` times in the window adds `d * anger[1] + ... + d * anger[c]`, because its occurrences use the ranks 1 to `c`.
2. Adding a position of difficulty `d` raises its count from `c` to `c + 1` and adds `d * anger[c + 1]`.
3. Removing a position lowers its count from `c` to `c - 1` and subtracts `d * anger[c]`.
4. An assignment inside the window is a removal followed by an addition. An assignment outside only edits the working array.
5. Applying assignments in increasing time and undoing them in decreasing time keeps the working array equal to the state of the query.
6. The block order makes `activeLeft` move at most one block per query, `activeRight` sweep each block range once per `rightBlock`, and `activeTime` sweep once per block pair.
7. `activeScore` is a 64-bit sum, so no partial value overflows.

Undoing an assignment needs the old value, so the parse stores the value at the position before the change. Answers are kept in a slot named by `answerIndex`, which restores input order after the sort.

## Code

**Input.** One buffer holds the whole stream, and the scanner accepts any layout.

```cpp
char *inputBuffer = nullptr;
size_t scanOffset = 0;

void loadWholeInput() {
  size_t capacity = 1u << 21;
  char *buffer = static_cast<char *>(std::malloc(capacity));
  size_t used = 0;
  for (;;) {
    if (used + 2 >= capacity) {
      capacity <<= 1;
      buffer = static_cast<char *>(std::realloc(buffer, capacity));
    }
    size_t taken = std::fread(buffer + used, 1, capacity - used - 1, stdin);
    used += taken;
    if (taken == 0) break;
  }
  buffer[used] = '\0';
  inputBuffer = buffer;
}

inline int nextInteger() {
  const char *cursor = inputBuffer + scanOffset;
  while (*cursor && (*cursor < '0' || *cursor > '9')) ++cursor;
  int value = 0;
  while (*cursor >= '0' && *cursor <= '9') {
    value = value * 10 + (*cursor - '0');
    ++cursor;
  }
  scanOffset = static_cast<size_t>(cursor - inputBuffer);
  return value;
}
```

**Output.** Answers become bytes in a 128 KiB buffer and flush in blocks.

```cpp
constexpr size_t outputCapacity = 1u << 17;
char outputBuffer[outputCapacity];
size_t outputUsed = 0;

inline void flushOutput() {
  if (outputUsed != 0) {
    std::fwrite(outputBuffer, 1, outputUsed, stdout);
    outputUsed = 0;
  }
}

inline void writeAnswer(long long value) {
  char digits[24];
  int length = 0;
  if (value == 0) {
    digits[length++] = '0';
  }
  while (value > 0) {
    digits[length++] = static_cast<char>('0' + value % 10);
    value /= 10;
  }
  for (int index = 0; index < (length >> 1); ++index) {
    char swapped = digits[index];
    digits[index] = digits[length - 1 - index];
    digits[length - 1 - index] = swapped;
  }
  digits[length++] = '\n';
  if (outputUsed + static_cast<size_t>(length) >= outputCapacity) flushOutput();
  std::memcpy(outputBuffer + outputUsed, digits, static_cast<size_t>(length));
  outputUsed += static_cast<size_t>(length);
}
```

**Query order.** A record holds the window ends, the time, the answer slot and two block numbers. The comparator snakes over blocks in `leftEnd`, then `rightEnd`, then `timeIndex`.

```cpp
struct QueryRecord {
  int leftEnd;
  int rightEnd;
  int timeIndex;
  int answerIndex;
  int leftBlock;
  int rightBlock;
};

int integerSquareRoot(int value) {
  int low = 0;
  int high = value < 65536 ? value : 65536;
  while (low < high) {
    int middle = low + (high - low + 1) / 2;
    if (static_cast<long long>(middle) * middle <= value) {
      low = middle;
    } else {
      high = middle - 1;
    }
  }
  return low;
}

int cubeRootFloor(long long value) {
  int low = 1;
  int high = 1;
  while (static_cast<long long>(high) * high * high <= value) high <<= 1;
  while (low < high) {
    int middle = low + (high - low) / 2;
    if (static_cast<long long>(middle) * middle * middle <= value) {
      low = middle + 1;
    } else {
      high = middle;
    }
  }
  return low - 1;
}

bool queryBefore(const QueryRecord &first, const QueryRecord &second) {
  if (first.leftBlock != second.leftBlock) return first.leftBlock < second.leftBlock;
  if (first.rightBlock != second.rightBlock) {
    if (first.leftBlock & 1) return first.rightBlock > second.rightBlock;
    return first.rightBlock < second.rightBlock;
  }
  if ((first.leftBlock + first.rightBlock) & 1) return first.timeIndex > second.timeIndex;
  return first.timeIndex < second.timeIndex;
}
```

**Reading the array.** `largestDifficulty` sizes the count table. The array is stored twice: the sweep starts from the initial copy, and the parse keeps a live copy to record the value before each assignment.

```cpp
  const int problemCount = nextInteger();
  int *currentValues = static_cast<int *>(std::malloc(sizeof(int) * (problemCount + 2)));
  int *initialValues = static_cast<int *>(std::malloc(sizeof(int) * (problemCount + 2)));
  int largestDifficulty = 0;
  for (int position = 1; position <= problemCount; ++position) {
    int difficulty = nextInteger();
    currentValues[position] = difficulty;
    initialValues[position] = difficulty;
    if (difficulty > largestDifficulty) largestDifficulty = difficulty;
  }
  int *angerValues = static_cast<int *>(std::malloc(sizeof(int) * (problemCount + 2)));
  for (int occurrence = 1; occurrence <= problemCount; ++occurrence) {
    angerValues[occurrence] = nextInteger();
  }
  const int operationCount = nextInteger();
```

**Reading operations.** A type 1 line becomes a query with the current update count as its time. A type 2 line stores the previous and the next value. A run with no queries prints nothing.

```cpp
  QueryRecord *queries = static_cast<QueryRecord *>(std::malloc(sizeof(QueryRecord) * (operationCount + 2)));
  int queryCount = 0;
  int *modificationPositions = static_cast<int *>(std::malloc(sizeof(int) * (operationCount + 2)));
  int *modificationPrevious = static_cast<int *>(std::malloc(sizeof(int) * (operationCount + 2)));
  int *modificationNext = static_cast<int *>(std::malloc(sizeof(int) * (operationCount + 2)));
  int updateCount = 0;
  for (int operationIndex = 0; operationIndex < operationCount; ++operationIndex) {
    const int operationType = nextInteger();
    const int firstArgument = nextInteger();
    const int secondArgument = nextInteger();
    if (operationType == 1) {
      QueryRecord &record = queries[queryCount];
      record.leftEnd = firstArgument;
      record.rightEnd = secondArgument;
      record.timeIndex = updateCount;
      record.answerIndex = queryCount;
      record.leftBlock = 0;
      record.rightBlock = 0;
      ++queryCount;
    } else {
      ++updateCount;
      modificationPositions[updateCount] = firstArgument;
      modificationPrevious[updateCount] = currentValues[firstArgument];
      modificationNext[updateCount] = secondArgument;
      currentValues[firstArgument] = secondArgument;
      if (secondArgument > largestDifficulty) largestDifficulty = secondArgument;
    }
  }

  if (queryCount == 0) {
    return 0;
  }
```

**Setting up the sweep.** Two pointers start on an empty window at time zero, and the answer array keeps one slot per query.

```cpp
  int blockSize = std::max(1, integerSquareRoot(problemCount));
  if (updateCount != 0) {
    blockSize = std::max(1, cubeRootFloor(static_cast<long long>(problemCount) * problemCount));
  }
  for (int queryIndex = 0; queryIndex < queryCount; ++queryIndex) {
    queries[queryIndex].leftBlock = queries[queryIndex].leftEnd / blockSize;
    queries[queryIndex].rightBlock = queries[queryIndex].rightEnd / blockSize;
  }
  std::sort(queries, queries + queryCount, queryBefore);

  int *workingValues = static_cast<int *>(std::malloc(sizeof(int) * (problemCount + 2)));
  std::memcpy(workingValues + 1, initialValues + 1, sizeof(int) * static_cast<size_t>(problemCount));
  int *occurrenceCounts = static_cast<int *>(std::malloc(sizeof(int) * (largestDifficulty + 2)));
  std::memset(occurrenceCounts, 0, sizeof(int) * static_cast<size_t>(largestDifficulty + 2));

  long long *answers = static_cast<long long *>(std::malloc(sizeof(long long) * (queryCount + 2)));

  long long activeScore = 0;
  int activeLeft = 1;
  int activeRight = 0;
  int activeTime = 0;

  int *__restrict counts = occurrenceCounts;
  int *__restrict work = workingValues;
  const int *__restrict anger = angerValues;
```

**Sweep.** Time moves first, then the four window edges. Every answered query stores its slot.

```cpp
  for (int queryIndex = 0; queryIndex < queryCount; ++queryIndex) {
    const int targetLeft = queries[queryIndex].leftEnd;
    const int targetRight = queries[queryIndex].rightEnd;
    const int targetTime = queries[queryIndex].timeIndex;
    while (activeTime < targetTime) {
      ++activeTime;
      const int position = modificationPositions[activeTime];
      const int replacement = modificationNext[activeTime];
      if (position >= activeLeft && position <= activeRight) {
        const int difficulty = work[position];
        const int remaining = --counts[difficulty];
        activeScore -= static_cast<long long>(difficulty) * anger[remaining + 1];
        work[position] = replacement;
        const int grown = ++counts[replacement];
        activeScore += static_cast<long long>(replacement) * anger[grown];
      } else {
        work[position] = replacement;
      }
    }
    while (activeTime > targetTime) {
      const int position = modificationPositions[activeTime];
      const int previous = modificationPrevious[activeTime];
      if (position >= activeLeft && position <= activeRight) {
        const int difficulty = work[position];
        const int remaining = --counts[difficulty];
        activeScore -= static_cast<long long>(difficulty) * anger[remaining + 1];
        work[position] = previous;
        const int grown = ++counts[previous];
        activeScore += static_cast<long long>(previous) * anger[grown];
      } else {
        work[position] = previous;
      }
      --activeTime;
    }
    while (activeLeft > targetLeft) {
      --activeLeft;
      const int difficulty = work[activeLeft];
      const int grown = ++counts[difficulty];
      activeScore += static_cast<long long>(difficulty) * anger[grown];
    }
    while (activeRight < targetRight) {
      ++activeRight;
      const int difficulty = work[activeRight];
      const int grown = ++counts[difficulty];
      activeScore += static_cast<long long>(difficulty) * anger[grown];
    }
    while (activeLeft < targetLeft) {
      const int difficulty = work[activeLeft];
      const int remaining = --counts[difficulty];
      activeScore -= static_cast<long long>(difficulty) * anger[remaining + 1];
      ++activeLeft;
    }
    while (activeRight > targetRight) {
      const int difficulty = work[activeRight];
      const int remaining = --counts[difficulty];
      activeScore -= static_cast<long long>(difficulty) * anger[remaining + 1];
      --activeRight;
    }
    answers[queries[queryIndex].answerIndex] = activeScore;
  }
```

**Finish.** Answers print in input order.

```cpp
  for (int answerIndex = 0; answerIndex < queryCount; ++answerIndex) {
    writeAnswer(answers[answerIndex]);
  }

  flushOutput();
  return 0;
```

## Complexity

| phase | time | space |
|---|---|---|
| read | `O(N + Q)` | one input buffer |
| sort | `O(Q log Q)` | one record per query |
| sweep | `O((N + Q)^(5/3))` moves | two arrays over `N` |
| output | `O(Q)` | one 128 KiB buffer |

| measure | Big O |
|---|---|
| time with assignments | `O((N + Q)^(5/3))` |
| time without assignments | `O((N + Q) * sqrt(N))` |
| space | `O(N + Q + largestDifficulty)` |

A direct scan of every range is `O(NQ)`, which is far larger for the maximum sizes. Removing the time dimension lowers the exponent from `5/3` to `3/2`, and the code picks the smaller block width for that case.
