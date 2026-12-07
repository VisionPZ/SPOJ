# RPLK — Kind and gently (SPOJ)

<https://www.spoj.com/problems/RPLK/>

## Problem

A staircase is cut from wooden boards, and each step takes one board height plus a fixed separator height. The task is the largest total height reachable with at most a given number of steps.

The first line holds the number of cases T. Each case starts with E, M, K, W: the board count, the overlap, the separator height and the step budget. Then E lines give each board's height and width. Print `Scenario #i: ` followed by the maximum total height, one line per case.

| item | bound |
|---|---|
| cases T | 1 to 200 in the small file, 1 to 10 in the large file |
| boards E | 1 to 100000 |
| overlap M | 1 to 1000 |
| separator K | 0 to 100000 |
| step budget W | 1 to 10000 |
| board width and height | 1 to 1000 |
| judge limit | 1000 ms, 1536 MB |

The board count reaches 100000, so one pass over the boards is affordable and a pass over every step is not.

Sample input:

```
3
5 1 1 3
6 2
5 10
4 20
3 15
1 1
3 1 0 5
3 15
2 20
1 60
2 1 1 25
15 10
12 10
```

Sample output:

```
Scenario #1: 19
Scenario #2: 15
Scenario #3: 145
```

## Idea

Take the tallest steps first, like picking the tallest books off a row of shelves. A counting array groups steps by board height, and one downward scan spends the budget without building the full step list.

A board of width WE yields WE div (M+1) steps, and every one of them is worth HE + K. Counting the steps of each height costs one array update per board. The downward scan visits at most 1001 heights per case, because the separator K is the same for every step in a case.

The naive way lists every step and sorts that list. The largest case holds up to 50 million steps, so the list is slow to build and slow to sort. Counting by height keeps the work linear in the boards, and the C++17 build reads the whole file in a few block reads.

## Why It Works

1. Each step occupies exactly M+1 units of board width.
2. A board of width WE therefore supplies WE div (M+1) steps.
3. A step cut from a board of height HE is worth HE + K.
4. All steps of one height have the same value.
5. Values are positive, so the best staircase uses L = min(W, total steps).
6. The best L steps are the L largest values, and a scan from tall heights to short visits them in order.

| term | meaning |
|---|---|
| `stepWidth` | width one step consumes, M+1 |
| `boardHeights` | heights of the boards in the current case |
| `boardStepCounts` | steps cut from each board |
| `stepsByHeight` | number of steps available at each board height |
| `highestHeight` | tallest board in the case |
| `remainingSteps` | steps still allowed |
| `totalHeight` | accumulated height, held in 64 bits |

The table names the data kept for one case.

A script trace for the first sample uses M = 1 and K = 1. The step width is 2, and the step values are 7, 6, 5, 4, and 2.

| board | steps | value per step |
|---|---|---|
| 6 x 2 | 1 | 7 |
| 5 x 10 | 5 | 6 |
| 4 x 20 | 10 | 5 |
| 3 x 15 | 7 | 4 |
| 1 x 1 | 0 | 2 |

Taking the three largest values gives 7 + 6 + 6 = 19. This matches the first sample answer.

Width division is exact integer division, so no rounding appears. The height array is sized from the tallest board seen, which avoids a fixed guess.

## Code

**Input.** One block-read loop grows a flat byte buffer, so the whole stream arrives in a few calls.

```cpp
void readInput() {
  size_t capacity = kBulkBytes;
  size_t length = 0;
  char *buffer = static_cast<char *>(std::malloc(capacity));
  for (;;) {
    if (length + static_cast<size_t>(kBulkBytes) > capacity) {
      capacity *= 2;
      buffer = static_cast<char *>(std::realloc(buffer, capacity));
    }
    size_t got = std::fread(buffer + length, 1, kBulkBytes, stdin);
    length += got;
    if (got < static_cast<size_t>(kBulkBytes)) {
      break;
    }
  }
  inputData = buffer;
  inputLength = static_cast<long>(length);
}
```

The buffer doubles only when the next 1 MiB block does not fit. A short read ends the loop, and the last `fread` call sets the exact byte count.

**Scanning.** `nextInt` walks the buffer once per number and skips any whitespace between numbers.

```cpp
inline int nextInt() {
  long cursor = inputCursor;
  bool negative = false;
  while (cursor < inputLength &&
         (inputData[cursor] < '0' || inputData[cursor] > '9')) {
    if (inputData[cursor] == '-') {
      negative = true;
    }
    ++cursor;
  }
  int value = 0;
  while (cursor < inputLength && inputData[cursor] >= '0' &&
         inputData[cursor] <= '9') {
    value = value * 10 + (inputData[cursor] - '0');
    ++cursor;
  }
  inputCursor = cursor;
  return negative ? -value : value;
}
```

The loop accepts a minus sign before the digits, and the case data below never needs it.

**Output.** Answers are formatted by hand into a 128 KiB byte buffer and written in blocks.

```cpp
void flushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputBuffer, 1, static_cast<size_t>(outputLength), stdout);
    outputLength = 0;
  }
}

inline void appendChar(char value) {
  if (outputLength == kFlushBytes) {
    flushOutput();
  }
  outputBuffer[outputLength++] = value;
}

void appendText(const char *text) {
  for (; *text != '\0'; ++text) {
    appendChar(*text);
  }
}

void appendNumber(int64_t value) {
  char digits[24];
  int digitCount = 0;
  bool negative = value < 0;
  uint64_t magnitude = negative
      ? static_cast<uint64_t>(-(value + 1)) + 1
      : static_cast<uint64_t>(value);
  if (magnitude == 0) {
    digits[digitCount++] = '0';
  }
  while (magnitude > 0) {
    digits[digitCount++] =
        static_cast<char>('0' + static_cast<int>(magnitude % 10));
    magnitude /= 10;
  }
  if (negative) {
    appendChar('-');
  }
  while (digitCount > 0) {
    appendChar(digits[--digitCount]);
  }
}
```

`appendNumber` writes zero and negative values correctly. Every answer in this problem is non-negative.

**Bucketing.** Three vectors are reused across cases, and one more pass counts the steps of each height.

```cpp
  std::vector<int> boardHeights;
  std::vector<int> boardStepCounts;
  std::vector<int64_t> stepsByHeight;
```

```cpp
    if (static_cast<int>(boardHeights.size()) < boardCount) {
      boardHeights.resize(static_cast<size_t>(boardCount));
      boardStepCounts.resize(static_cast<size_t>(boardCount));
    }
    int highestHeight = 0;
    for (int boardIndex = 0; boardIndex < boardCount; ++boardIndex) {
      int height = nextInt();
      int width = nextInt();
      boardHeights[boardIndex] = height;
      boardStepCounts[boardIndex] = width / stepWidth;
      if (height > highestHeight) {
        highestHeight = height;
      }
    }
    stepsByHeight.assign(static_cast<size_t>(highestHeight) + 1, 0);
    for (int boardIndex = 0; boardIndex < boardCount; ++boardIndex) {
      stepsByHeight[boardHeights[boardIndex]] += boardStepCounts[boardIndex];
    }
```

`stepsByHeight.assign` sets the array to the tallest height plus one and fills it with zeros. A board narrower than one step stores a zero and adds nothing.

**Greedy scan.** Heights are visited from tall to short until the budget runs out.

```cpp
    int64_t remainingSteps = maxSteps;
    int64_t totalHeight = 0;
    for (int heightCursor = highestHeight;
         heightCursor >= 0 && remainingSteps > 0; --heightCursor) {
      int64_t availableSteps = stepsByHeight[heightCursor];
      if (availableSteps == 0) {
        continue;
      }
      int64_t stepValue = static_cast<int64_t>(heightCursor) + separatorHeight;
      if (availableSteps > remainingSteps) {
        totalHeight += remainingSteps * stepValue;
        remainingSteps = 0;
      } else {
        totalHeight += availableSteps * stepValue;
        remainingSteps -= availableSteps;
      }
    }
```

The scan stops as soon as the budget is spent. `totalHeight` and `remainingSteps` use 64 bits, so a full case cannot overflow.

**Answer line.** Each answer goes into the byte buffer as text.

```cpp
    appendText("Scenario #");
    appendNumber(caseIndex);
    appendText(": ");
    appendNumber(totalHeight);
    appendChar('\n');
```

`flushOutput` sends the remaining bytes after the last case.

## Complexity

Boards are read once, then counted into height slots.

| phase | time | space |
|---|---|---|
| input read | one pass over the stream | one resizable input buffer |
| scanning | one pass over the numbers | no extra storage |
| bucketing | one pass over the boards | two board vectors |
| greedy scan | at most 1001 heights | constant scratch |
| output | one buffered write | one output buffer |

Bucketing and the greedy scan dominate the board read.

| measure | Big O |
|---|---|
| time | O(E + H) per case, with H the tallest board height |
| space | O(E + H) per case |

H is at most 1000, so the scan is a small constant. Listing and sorting every step would cost O(S log S) for up to 50 million steps.
