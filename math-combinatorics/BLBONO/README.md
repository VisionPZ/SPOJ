# BLBONO — Bono v3 (SPOJ)

<https://www.spoj.com/problems/BLBONO/>

## Problem

Several three-by-three boards sit side by side. Some cells are already filled. Players take turns filling one empty cell, and any board that gains a full row, column, or diagonal is removed. A player with no move loses, so we must name the winner under best play.

Input starts with `T`, the number of games. Each game gives `N`, then `N` nine-character binary strings. A `1` marks a filled cell, and cell `(r, c)` is character `(r-1)×3+c`. Output `Kang` when the first player wins and `Kung` when the second player wins, one line per game.

| Item | Bound |
|---|---|
| Games T | up to 1000 |
| Boards per game N | up to 1000 |
| Board cells | 9 per board |
| Total boards in one file | up to 1,000,000 |
| Input size at that maximum | about 10 MB |
| Judge limit | 1000 ms, 1536 MB |

Each board has only 512 possible states, so the whole game tree is tiny.

The sample has one empty board, two empty boards, and two partly filled boards:

```
3
1
000000000
2
000000000
000000000
2
100010000
101000000
```

The expected output is:

```
Kang
Kung
Kung
```

Two equal boards cancel, so the second and third games go to the second player.

## Idea

Treat each board as a pile in the game of Nim: piles combine by XOR, so two equal piles cancel. Give every one of the 512 board states a Grundy number (the smallest non-negative integer no move can reach), then XOR the numbers of the boards in a game. A nonzero result means the first player wins.

The numbers never change, so the program builds the full 512-entry table while it compiles. Each board at run time costs one nine-character read and one array lookup. A search over game trees would branch on every empty cell in every board, so the table replaces exponential work with one XOR per board.

## Why It Works

1. A board with a completed line has no legal move, so its Grundy number is zero.
2. Every other move fills one cell, so each successor mask is larger than the current mask.
3. Walking masks from 511 down to 0 means every successor value is already known.
4. A bit set records each reachable successor value, and the lowest clear bit is the Grundy number.
5. Disjoint boards combine by XOR, and a zero total means the player to move loses.
6. The compiler evaluates the whole table, so the binary carries the finished values.

| Term | Meaning |
|---|---|
| `boardMask` | nine bits describing filled cells |
| `winningLines` | the eight rows, columns, and diagonals |
| `grundyTable` | one Grundy number for each of the 512 masks |
| `combinedValue` | XOR of all board values in one game |

The table lists every value the program needs.

Grundy values for a few masks:

```
000000000  -> 1
100010000  -> 2
101000000  -> 2
111111111  -> 0
```

The two equal values in the third sample game give XOR zero, so the second player wins.

## Code

**Constants and line test.** Eight masks cover every row, column, and diagonal.

```cpp
constexpr int boardCellCount = 9;
constexpr int stateCount = 1 << boardCellCount;
constexpr int winningLines[8] = {7, 56, 448, 73, 146, 292, 273, 84};
constexpr std::size_t outputBlockBytes = 1u << 17;
constexpr std::size_t initialReadBytes = 1u << 20;
```

**Winning-line test.** A mask is dead when it contains a whole line.

```cpp
constexpr bool hasWinningLine(int boardMask) {
  for (int lineIndex = 0; lineIndex < 8; ++lineIndex) {
    int lineMask = winningLines[lineIndex];
    if ((boardMask & lineMask) == lineMask) return true;
  }
  return false;
}
```

**Compile-time table.** The constructor walks masks downward, so successors are ready.

```cpp
struct GrundyTable {
  int values[stateCount];
  constexpr GrundyTable() : values{} {
    for (int boardMask = stateCount - 1; boardMask >= 0; --boardMask) {
      if (hasWinningLine(boardMask)) {
        values[boardMask] = 0;
        continue;
      }
      unsigned seenValues = 0;
      for (int cellIndex = 0; cellIndex < boardCellCount; ++cellIndex) {
        int cellBit = 1 << cellIndex;
        if (boardMask & cellBit) continue;
        seenValues |= 1u << static_cast<unsigned>(values[boardMask | cellBit]);
      }
      int mexValue = 0;
      while (seenValues & (1u << static_cast<unsigned>(mexValue))) ++mexValue;
      values[boardMask] = mexValue;
    }
  }
};

constexpr GrundyTable grundyTable{};
```

The loop visits 512 masks once. A bit set marks each reachable value, and the lowest clear bit becomes the stored number. `constexpr` moves the finished table into the binary, so startup does no work.

**Bulk input.** One buffer grows by doubling and reads the whole stream in large blocks.

```cpp
std::size_t readAllInput(char **inputData) {
  std::size_t capacity = initialReadBytes;
  char *buffer = static_cast<char *>(std::malloc(capacity));
  std::size_t length = 0;
  while (true) {
    if (length == capacity) {
      capacity *= 2;
      buffer = static_cast<char *>(std::realloc(buffer, capacity));
    }
    std::size_t bytesRead = std::fread(buffer + length, 1, capacity - length, stdin);
    length += bytesRead;
    if (bytesRead == 0) break;
  }
  *inputData = buffer;
  return length;
}
```

`fread` fills a large block per call instead of one line, and doubling keeps total copying linear. The whole file lands in one buffer before any parsing starts.

**Scanner.** Two readers walk the buffer by pointer with no per-byte allocation.

```cpp
  auto nextInteger = [&]() -> int {
    int value = 0;
    while (scanPos < inputEnd && (*scanPos < '0' || *scanPos > '9')) ++scanPos;
    while (scanPos < inputEnd && *scanPos >= '0' && *scanPos <= '9') {
      value = value * 10 + (*scanPos - '0');
      ++scanPos;
    }
    return value;
  };

  auto nextBoardMask = [&]() -> int {
    while (scanPos < inputEnd && *scanPos != '0' && *scanPos != '1') ++scanPos;
    int maskValue = 0;
    if (inputEnd - scanPos >= boardCellCount) {
      for (int cellIndex = 0; cellIndex < boardCellCount; ++cellIndex) {
        maskValue = (maskValue << 1) | (*scanPos - '0');
        ++scanPos;
      }
    } else {
      while (scanPos < inputEnd && (*scanPos == '0' || *scanPos == '1')) {
        maskValue = (maskValue << 1) | (*scanPos - '0');
        ++scanPos;
      }
    }
    return maskValue;
  };
```

`nextInteger` reads a decimal count. `nextBoardMask` consumes nine bits on the common path, so leading zeros survive. The tail path stops at end of input and tolerates a final line without a newline.

**Game resolution.** Board values XOR inside each game, and names collect in a block buffer.

```cpp
  char outputBuffer[outputBlockBytes];
  std::size_t outputLength = 0;

  auto flushOutput = [&]() {
    if (outputLength > 0) {
      std::fwrite(outputBuffer, 1, outputLength, stdout);
      outputLength = 0;
    }
  };

  auto appendName = [&](const char *name, std::size_t nameLength) {
    if (outputLength + nameLength + 1 > outputBlockBytes) flushOutput();
    std::memcpy(outputBuffer + outputLength, name, nameLength);
    outputLength += nameLength;
    outputBuffer[outputLength++] = '\n';
  };
```

The buffer holds 128 KiB, so 1000 result lines cost one write. A flush happens only when the next name would overflow the block.

**Main loop.** Each game reads exactly N boards and turns the XOR into a name.

```cpp
  int gameCount = nextInteger();
  for (int gameIndex = 0; gameIndex < gameCount; ++gameIndex) {
    int boardCount = nextInteger();
    int combinedValue = 0;
    for (int boardIndex = 0; boardIndex < boardCount; ++boardIndex) {
      combinedValue ^= grundyTable.values[nextBoardMask()];
    }
    if (combinedValue != 0) {
      appendName("Kang", 4);
    } else {
      appendName("Kung", 4);
    }
  }
  flushOutput();
  std::free(inputData);
  return 0;
}
```

A zero XOR hands the win to the second player. One final flush writes the remaining names.

## Complexity

The table is fixed at 512 states and runs at compile time, so only the input pass costs anything at run time.

| Phase | Time | Space |
|---|---|---|
| Grundy table | 512 masks times 9 cells, at compile time | 512 integers |
| Read input | one pass over all bytes | one input buffer |
| Scan and XOR | one pass over all board strings | one integer per game |
| Output | one line per game | one 128 KiB block |

| Measure | Big O |
|---|---|
| Time | O(512 × 9 + B + T), with B total boards |
| Space | O(B + T) |

The table lets each of up to one million boards cost one lookup, while a game-tree search would grow exponentially.
