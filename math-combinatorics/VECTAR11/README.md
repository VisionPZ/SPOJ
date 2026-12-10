# VECTAR11 — Game of Squares (SPOJ)

<https://www.spoj.com/problems/VECTAR11/>

## Problem

Two players subtract a positive perfect square from a number in turn. The player who faces zero loses, and both players play optimally. Report whether the first player wins for each given number.

The first line holds the test count `T`. Each later line holds one starting number. Print `Win` or `Lose` on its own line for each number.

| item | bound |
|---|---|
| test count T | up to 100000 |
| starting number n | up to 1000000 |
| judge limit | 500 ms, 1536 MB |

The largest query sets the table size, and the losing numbers set the marking work.

Sample input:

```
3
1
2
3
```

Sample output:

```
Win
Lose
Win
```

## Idea

A number is losing when each square move lands on a winning number, like safe rungs of a ladder that never sit a square apart. The program walks the numbers upward once. A losing number marks the numbers one square above it as winning, like crossing names off a list.

The walk costs one store per losing number and square pair, about 10 million stores at the largest bound. The earlier way tested each number against each square, over ten times more work at the same bound. Precompute once, then answer each query by table lookup.

## Why It Works

1. Zero is losing because no square can be subtracted.
2. If a number is losing, each number one square above it is winning, because one move reaches it.
3. Walking upward, a number not yet marked has no square move to a smaller losing number, so it is losing.
4. Each smaller number is classified before the current one, so the mark set is complete at each step.
5. Marking each losing number once leaves each winning number marked by a losing predecessor.
6. Each query reads the finished table in constant time.

| term | meaning |
|---|---|
| `isWinning` | table that marks each number as winning or losing |
| `squareValues` | perfect squares up to the largest query |
| `queryValues` | starting numbers read from input |
| `largestNumber` | highest starting number, the table limit |

The table covers each value that any query can reach.

A script-generated trace of the losing numbers up to 22:

```
0 2 5 7 10 12 15 17 20 22
```

For example, 8 is winning because subtracting 1 reaches the losing number 7. The number 9 is winning because it is a square and 9 - 9 = 0. The number 10 is losing because each square move from 10 reaches a winning number.

## Code

**Constants and scanner.** The table, query list, and buffers are fixed arrays. The scanner reads one integer at a time from the loaded input.

```cpp
constexpr int MAX_VALUE = 1000000;
constexpr int MAX_CASES = 100000;
constexpr int MAX_SQUARE_ROOT = 1000;
constexpr size_t INPUT_CAPACITY = 1 << 20;
constexpr size_t OUTPUT_CAPACITY = 1 << 17;

uint8_t isWinning[MAX_VALUE + 1];
int queryValues[MAX_CASES];
int squareValues[MAX_SQUARE_ROOT];
char inputBuffer[INPUT_CAPACITY];
char outputBuffer[OUTPUT_CAPACITY];

inline int readInteger(const char *data, size_t length, size_t &cursor) {
  while (cursor < length && (data[cursor] < '0' || data[cursor] > '9')) {
    ++cursor;
  }
  int value = 0;
  while (cursor < length && data[cursor] >= '0' && data[cursor] <= '9') {
    value = value * 10 + (data[cursor] - '0');
    ++cursor;
  }
  return value;
}
```

`readInteger` skips each byte that is not a digit, so spaces, line breaks, and CRLF all work. It builds each value one digit at a time and advances `cursor` past the digits.

**Reading and table build.** The program loads all input, stores each query, and finds `largestNumber`. It then lists the squares and performs the upward mark.

```cpp
  size_t inputLength = fread(inputBuffer, 1, INPUT_CAPACITY, stdin);
  size_t cursor = 0;
  int caseCount = readInteger(inputBuffer, inputLength, cursor);
  if (caseCount < 0) {
    caseCount = 0;
  }
  if (caseCount > MAX_CASES) {
    caseCount = MAX_CASES;
  }
  int largestNumber = 0;
  for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    int number = readInteger(inputBuffer, inputLength, cursor);
    queryValues[caseIndex] = number;
    if (number > largestNumber) {
      largestNumber = number;
    }
  }
  int squareCount = 0;
  for (int root = 1; root <= MAX_SQUARE_ROOT; ++root) {
    int square = root * root;
    if (square > largestNumber) {
      break;
    }
    squareValues[squareCount] = square;
    ++squareCount;
  }
  for (int number = 0; number <= largestNumber; ++number) {
    if (isWinning[number]) {
      continue;
    }
    for (int squareIndex = 0; squareIndex < squareCount; ++squareIndex) {
      int target = number + squareValues[squareIndex];
      if (target > largestNumber) {
        break;
      }
      isWinning[target] = 1;
    }
  }
```

A single `fread` fills `inputBuffer`, so the read cost is one pass over the input. The table ends at `largestNumber`, so no unused states are built. An unmarked number is losing, and its square shifts become winning. The inner loop stops once the target passes the table end.

**Buffered output.** Answers are copied into `outputBuffer` and flushed in 128 KiB blocks.

```cpp
  size_t outputLength = 0;
  for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    if (outputLength + 8 > OUTPUT_CAPACITY) {
      fwrite(outputBuffer, 1, outputLength, stdout);
      outputLength = 0;
    }
    if (isWinning[queryValues[caseIndex]]) {
      memcpy(outputBuffer + outputLength, "Win\n", 4);
      outputLength += 4;
    } else {
      memcpy(outputBuffer + outputLength, "Lose\n", 5);
      outputLength += 5;
    }
  }
  fwrite(outputBuffer, 1, outputLength, stdout);
```

No answer allocates a string. Each answer is a four-byte or five-byte copy. One final write drains the remaining text.

## Complexity

The sweep builds a table once, and queries only read it.

| phase | time | space |
|---|---|---|
| input read | one pass over all bytes | one input buffer |
| table build | one store per losing number and square pair | boolean table and square list |
| answer loop | one lookup per query | 128 KiB block buffer |

The build dominates the total work.

| measure | Big O |
|---|---|
| time | O(M + K sqrt M + T), M is the largest number and K the losing count below it |
| space | O(M) |

About 14 thousand numbers below one million are losing, and the build makes about 10 million stores. A scan of each square for each number instead costs about M sqrt M.

A per-query recursive search would revisit the same states for each test case. The shared table removes that repeated work.
