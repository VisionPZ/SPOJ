# G11182 — CRUZ Grado 11 (SPOJ)

<https://www.spoj.com/problems/G11182/>

## Problem

Draw double leading word crosses from lines holding four uppercase words. Each pair crosses at its earliest shared letter, with the two horizontal words on one line.

Input is a series of lines with four words, ended by a line holding a single #. For every line, print the four words in input order with single spaces, then draw the two vertical words around one shared baseline. Exactly three spaces separate the two horizontal words, and one blank line separates consecutive output sets. When either pair shares no letter, print Unable to make two crosses instead of the drawing.

The bounds that shape the drawing:

| item | bound |
|---|---|
| words per line | 4 |
| letters per word | 1 to 10 uppercase |
| input lines | until a line holding a single # |
| source limit | 50000 bytes |
| judge limit | 1000 ms, 1536 MB |

The ten-letter word length bounds every printed row.

Sample input:

```text
MATCHES CHEESECAKE PICNIC EXCUSES
PEANUT BANANA VACUUM GREEDY
#
```

Sample output:

```text
MATCHES CHEESECAKE PICNIC EXCUSES
 C
 H
 E
 E
 S
 E          E
 C          X
MATCHES   PICNIC
 K          U
 E          S
            E
            S

PEANUT BANANA VACUUM GREEDY
Unable to make two crosses
```

One blank line separates the two output sets.

## Idea

Picture each vertical word as a ribbon hanging from a hook, with the shared letter at hook height. Two hooks share one horizontal baseline. The leading cross is the earliest horizontal letter found in the vertical word, paired with its earliest position there. A nested scan finds that pair, then the drawing prints letters above, on, and below the baseline. Trying every alignment would draw many invalid crosses. Find two leading pairs, then paint two letter columns on one baseline.

## Why It Works

1. The outer scan walks the horizontal letters from the left.
2. The inner scan takes the first occurrence of that letter in the vertical word.
3. The second column starts three cells after the first horizontal word.
4. Letters before the shared index sit above the baseline, and later letters sit below.
5. A missing shared letter makes the crosses impossible, so the message replaces the drawing.
6. A blank line before each subsequent set keeps consecutive output sets separated.

The names below drive the cross search and painting:

| term | meaning |
|---|---|
| `findCrossIndex` | returns the leading shared position pair |
| `firstCross` | first word pair and their shared cell |
| `secondCross` | second word pair and their shared cell |
| `firstColumn` | column of the first vertical word |
| `rightColumn` | column of the second vertical word |
| `aboveCount` | rows painted above the baseline |
| `belowCount` | rows painted below the baseline |

These values fix both vertical columns and the row counts.

A script trace from the generator:

```
cross 1: (1, 7) letter A
cross 2: (2, 2) letter C
line row: 'MATCHES   PICNIC'
hang 1 above (top to line): CHEESEC
hang 1 below the line: KE
hang 2 above: EX  below: USES
```

The trace places CHEESEC above and KE below at column 1, matching the sample drawing.

## Code

**Bulk input and buffered output.** One `fread` loop fills `inputData`; one buffer holds output until 128 KiB.

```cpp
#include <algorithm>
#include <cstdio>
#include <string>
#include <utility>
#include <vector>

static const int flushBlockBytes = 1 << 17;
static const int rowCells = 128;

static std::string readInputBytes() {
  std::string data;
  char chunk[65536];
  size_t got;
  while ((got = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    data.append(chunk, got);
  }
  return data;
}

static void appendOutput(std::string &outputBuffer, const char *text, size_t len) {
  outputBuffer.append(text, len);
  if (static_cast<int>(outputBuffer.size()) >= flushBlockBytes) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    outputBuffer.clear();
  }
}
```

The whole stream is read once, so a line read does not repeat.
The buffer flushes only after 128 KiB of text.
The final flush after the loop writes the remainder.

**Leading cross search.** The nested scan returns the first shared cell and `(-1, -1)` when there is none.

```cpp
static std::pair<int, int> findCrossIndex(const std::string &horizontalWord,
                                          const std::string &verticalWord) {
  for (int h = 0; h < static_cast<int>(horizontalWord.size()); h++) {
    for (int v = 0; v < static_cast<int>(verticalWord.size()); v++) {
      if (horizontalWord[h] == verticalWord[v]) {
        return std::make_pair(h, v);
      }
    }
  }
  return std::make_pair(-1, -1);
}
```

The outer loop fixes the horizontal index.
The inner loop fixes the vertical index.
Returning at the first match gives the leading cell.

**Row painting.** A zero character marks an absent word, and trailing spaces never print.

```cpp
static void appendCrossRow(std::string &outputBuffer,
                           int leftColumn,
                           char leftCharacter,
                           int rightColumn,
                           char rightCharacter) {
  char row[rowCells];
  for (int i = 0; i < rowCells; i++) {
    row[i] = ' ';
  }
  int lastColumn = -1;
  if (leftCharacter != '\0') {
    row[leftColumn] = leftCharacter;
    lastColumn = leftColumn;
  }
  if (rightCharacter != '\0') {
    row[rightColumn] = rightCharacter;
    if (rightColumn > lastColumn) {
      lastColumn = rightColumn;
    }
  }
  if (lastColumn >= 0) {
    appendOutput(outputBuffer, row, static_cast<size_t>(lastColumn + 1));
  }
  appendLit(outputBuffer, "\n");
}
```

`appendCrossRow` writes one drawing row.
A zero character means the word has no letter on that row.
Only the cells up to the last painted column leave the buffer.

**Word echo, placement, and drawing.** Four words print with single spaces, then both columns paint on one baseline.

```cpp
    if (printedAny) {
      appendLit(outputBuffer, "\n");
    }
    printedAny = true;

    appendStr(outputBuffer, words[0]);
    appendLit(outputBuffer, " ");
    appendStr(outputBuffer, words[1]);
    appendLit(outputBuffer, " ");
    appendStr(outputBuffer, words[2]);
    appendLit(outputBuffer, " ");
    appendStr(outputBuffer, words[3]);
    appendLit(outputBuffer, "\n");

    std::pair<int, int> firstCross = findCrossIndex(words[0], words[1]);
    std::pair<int, int> secondCross = findCrossIndex(words[2], words[3]);
    if (firstCross.first < 0 || secondCross.first < 0) {
      appendLit(outputBuffer, "Unable to make two crosses\n");
      continue;
    }

    int firstColumn = firstCross.first;
    int firstVerticalIndex = firstCross.second;
    int secondColumn = secondCross.first;
    int secondVerticalIndex = secondCross.second;
    int rightColumn = static_cast<int>(words[0].size()) + 3 + secondColumn;

    int aboveCount = std::max(firstVerticalIndex, secondVerticalIndex);
    for (int rowOffset = 0; rowOffset < aboveCount; rowOffset++) {
      int firstIndex = rowOffset - (aboveCount - firstVerticalIndex);
      int secondIndex = rowOffset - (aboveCount - secondVerticalIndex);
      char leftCharacter = firstIndex >= 0 ? words[1][firstIndex] : '\0';
      char rightCharacter = secondIndex >= 0 ? words[3][secondIndex] : '\0';
      appendCrossRow(outputBuffer, firstColumn, leftCharacter, rightColumn, rightCharacter);
    }

    appendStr(outputBuffer, words[0]);
    appendLit(outputBuffer, "   ");
    appendStr(outputBuffer, words[2]);
    appendLit(outputBuffer, "\n");

    int belowFirst = static_cast<int>(words[1].size()) - firstVerticalIndex - 1;
    int belowSecond = static_cast<int>(words[3].size()) - secondVerticalIndex - 1;
    int belowCount = std::max(belowFirst, belowSecond);
    for (int rowOffset = 0; rowOffset < belowCount; rowOffset++) {
      int firstIndex = firstVerticalIndex + 1 + rowOffset;
      int secondIndex = secondVerticalIndex + 1 + rowOffset;
      char leftCharacter =
          firstIndex < static_cast<int>(words[1].size()) ? words[1][firstIndex] : '\0';
      char rightCharacter =
          secondIndex < static_cast<int>(words[3].size()) ? words[3][secondIndex] : '\0';
      appendCrossRow(outputBuffer, firstColumn, leftCharacter, rightColumn, rightCharacter);
    }
```

A blank line is skipped, and a trimmed line holding only `#` ends the input.
Words split on spaces and tabs, four at a time.
One blank line separates consecutive output sets.
The two vertical columns share the baseline row.

## Complexity

Each line pays one bounded search and one bounded painting pass.

| phase | time | space |
|---|---|---|
| input read | one pass over the input text | one input string |
| cross search | at most 100 letter comparisons per pair | four word strings |
| painting | at most nineteen rows per set | one fixed row buffer |

The word length keeps both the search and the painted rows small.

| measure | Big O |
|---|---|
| time | O(L) per line for L input characters |
| space | O(L) for one line and one row |

Trying every alignment for each pair would multiply work by word length.
