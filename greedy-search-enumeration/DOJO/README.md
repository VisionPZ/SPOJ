# DOJO — With a Pit of Death (SPOJ)

<https://www.spoj.com/problems/DOJO/>

## Problem

A dojo is a rectangle of floor tiles with one square pit removed. Decide whether the remaining floor can be covered exactly by tatami mats that each span two adjacent tiles.

Each test case gives four integers: `n`, `m`, `i`, `j`. They are the row count, column count, pit row, and pit column. The pit sits at row `i`, column `j`. Print `Possible.` when a covering exists, otherwise `Impossible.`, one line per case in input order. The judge ignores extra whitespace.

| item | bound |
|---|---|
| test cases T | 1 to 1000 |
| rows n | 1 to 32 |
| columns m | 1 to 10^2000 |
| pit row i | 1 to n |
| pit column j | 1 to m |
| judge limit | 150 ms, 1536 MB |

The column count and pit column can reach 2000 digits, so the program reads only their last digit.

Sample input:

```
2
3 3 2 2
3 3 1 2
```

Sample output:

```
Possible.
Impossible.
```

## Idea

Color the floor like a chessboard. Every mat covers one black tile and one white tile, like pairing two socks of opposite color.

An odd-by-odd floor has one spare tile of the color that holds all four corners. A covering exists exactly when the pit removes a tile of that color. So the whole answer is three parity checks.

Per case the program reads four numbers and does four remainders by two. That is constant work per case, plus one digit scan over each token.

A tiling search would try many mat placements per case, and converting a 2000-digit column to `long long` overflows.

## Why It Works

1. Every mat covers two adjacent tiles, one black and one white.
2. A complete covering needs equal counts of both shades.
3. A floor with an even area leaves an odd number of tiles after the pit, so no covering exists.
4. An odd-by-odd floor has one extra tile of the corner shade, so the pit must remove that shade.
5. With row 1 and column 1 black, tile (`i`, `j`) is black exactly when `i + j` is even.
6. When both sides are odd and the pit is black, the floor always tiles. An odd pit row splits the board into rectangles with even sides, and an even pit row leaves a 3 by 3 ring with even strips around it.
7. Only parities enter the decision, so the last decimal digit is enough.

| term | meaning |
|---|---|
| `rowParity` | parity of the row count n |
| `columnParity` | parity of the column count m |
| `pitRowParity` | parity of the pit row i |
| `pitColumnParity` | parity of the pit column j |

The term table lists every value the decision uses.

A script-generated example, confirmed by the compiled program:

| rows | columns | pit row | pit column | reason | verdict |
|---|---|---|---|---|---|
| 3 | 3 | 2 | 2 | both odd, pit sum 4 even | `Possible.` |
| 5 | 7 | 3 | 4 | both odd, pit sum 7 odd | `Impossible.` |
| 1 | 9 | 1 | 5 | both odd, pit sum 6 even | `Possible.` |
| 4 | 6 | 2 | 3 | row count even | `Impossible.` |
| 3 | 2000 digits | 2 | 2 | both odd, pit sum 4 even | `Possible.` |

The 2000-digit row is the number 10^2000 − 1. Its last digit is 9, so the column parity is odd, and the program prints `Possible.` without any big-integer arithmetic.

## Code

**Scanner and parity reader.** The reader pulls stdin in 64 KiB blocks and never builds a machine integer for a long token.

```cpp
constexpr int readBlockBytes = 1 << 16;
constexpr int writeBlockBytes = 1 << 17;
constexpr int possibleLineBytes = 10;
constexpr int impossibleLineBytes = 12;

char readBlock[readBlockBytes];
int readLength = 0;
int readPos = 0;

inline int takeChar() {
  if (readPos == readLength) {
    readLength = static_cast<int>(fread(readBlock, 1, readBlockBytes, stdin));
    readPos = 0;
    if (readLength <= 0) return -1;
  }
  return static_cast<unsigned char>(readBlock[readPos++]);
}

inline void skipSeparators(int &ch) {
  while (ch != -1 && (ch < '0' || ch > '9')) ch = takeChar();
}

long long readInteger() {
  int ch = takeChar();
  skipSeparators(ch);
  long long value = 0;
  while (ch >= '0' && ch <= '9') {
    value = value * 10 + (ch - '0');
    ch = takeChar();
  }
  return value;
}

int readParity() {
  int ch = takeChar();
  skipSeparators(ch);
  int lastDigit = 0;
  while (ch >= '0' && ch <= '9') {
    lastDigit = ch - '0';
    ch = takeChar();
  }
  return lastDigit & 1;
}
```

`takeChar` refills `readBlock` only when the buffer runs dry, so the cost is one pass over stdin.
`skipSeparators` treats any non-digit as a separator, which covers spaces, tabs, `CR`, and blank lines.
`readParity` overwrites `lastDigit` on every digit, so a token of any length costs one pass and one `int`.

**Block writer.** Answers collect in a 128 KiB block and leave in a small number of writes.

```cpp
char writeBlock[writeBlockBytes];
int writeLength = 0;

void flushOutput() {
  if (writeLength > 0) {
    fwrite(writeBlock, 1, static_cast<size_t>(writeLength), stdout);
    writeLength = 0;
  }
}

inline void appendText(const char *text, int length) {
  if (writeLength + length > writeBlockBytes) flushOutput();
  memcpy(writeBlock + writeLength, text, static_cast<size_t>(length));
  writeLength += length;
}
```

`appendText` copies a fixed line and flushes only when the block would overflow.
`flushOutput` writes the remaining bytes once at the end.
The fixed line lengths are the constants `possibleLineBytes` and `impossibleLineBytes`.

**Case loop.** Each case reduces to three parity tests.

```cpp
int main() {
  const long long caseCount = readInteger();
  static const char possibleLine[] = "Possible.\n";
  static const char impossibleLine[] = "Impossible.\n";
  for (long long caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    const int rowParity = readParity();
    const int columnParity = readParity();
    const int pitRowParity = readParity();
    const int pitColumnParity = readParity();
    if (rowParity == 1 && columnParity == 1 && pitRowParity == pitColumnParity) {
      appendText(possibleLine, possibleLineBytes);
    } else {
      appendText(impossibleLine, impossibleLineBytes);
    }
  }
  flushOutput();
  return 0;
}
```

The loop reads exactly four tokens per case, so state cannot leak between cases.
The test `pitRowParity == pitColumnParity` is the same as `i + j` being even.
The final `flushOutput` sends the last partial block.

## Complexity

| phase | time | space |
|---|---|---|
| input read | one pass over stdin bytes | 64 KiB read block |
| parity tests | one digit scan per token | four `int` values |
| output | one copy per line, block flush | 128 KiB write block |

The phase table shows that only the total digit count of the input affects the runtime.

| measure | Big O |
|---|---|
| time | O(total input bytes) |
| space | O(1) beyond the two fixed blocks |

The space bound is constant because no token is stored.

A mat-placement search explores exponentially many layouts, and a 64-bit parse of a 2000-digit column overflows.
