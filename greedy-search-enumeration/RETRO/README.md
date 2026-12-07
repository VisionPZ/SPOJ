# RETRO — Retrovirus (SPOJ)

<https://www.spoj.com/problems/RETRO/>

## Problem

Two RNA strands share one length. A query names a segment of the first strand and a segment of the second strand, both of the same length `L`, and asks how many aligned characters are equal. Positions count from one, and every named segment fits inside both strands. Print one count per query, in input order.

The input holds `strandLength`, the two strands, `queryCount`, then one line with `X`, `Y`, and `L` per query.

| item | bound |
|---|---|
| `strandLength` | 1 to 1000 |
| `queryCount` | 1 to 1000000 |
| query region | fits inside both strands |
| judge limit | 500 ms, 1536 MB |

A million queries set the design target: each answer must cost a constant number of operations after one shared precomputation, since comparing `L` characters per query allows 10^9 character tests.

Sample input:

```
7
AUGCAAG
GGAUGCG
2
1 3 4
6 1 2
```

Sample output:

```
4
1
```

## Idea

Recounting a segment for every query repeats the same character tests, like re-reading a page for each question about it. Build one reusable table instead. Cell `similarityTable[i][j]` holds the number of equal character pairs along the two suffixes that start at `i` in the first strand and at `j` in the second strand. The answer for a query is the cell at the segment start minus the cell one step past the segment end, because the overlapping tail cancels.

The table fills from the end backwards. A cell equals one match bit plus the cell on its lower-right diagonal, so every cell needs one comparison and one addition. That pass costs `strandLength²` steps and serves every query afterwards.

Input and output carry the rest of the cost. The program reads stdin into one static buffer with `fread`, parses digits with a hand scanner over `inputBytes`, and precomputes the finished decimal line for every answer from 0 to 1000 in `answerDigits`. Answers are copied into a 256 KiB block and written with `fwrite`, so no per-query allocation or formatting happens.

## Why It Works

1. `similarityTable[i][j]` counts equal pairs `(i + k, j + k)` while both indices stay inside the strands.
2. Filling runs from `strandLength - 1` down to 0, so the cell at `(i + 1, j + 1)` is final when `(i, j)` is written.
3. A cell adds one when the two characters match and zero otherwise.
4. Matches inside a segment equal the suffix count at the start minus the suffix count at `start + L`, because shared positions cancel exactly.
5. Row `strandLength` and column `strandLength` stay zero, so the subtraction at the end of a segment reads a defined cell.
6. A count never passes `strandLength`, so a 16-bit cell holds every value.
7. Every query answer lies between 0 and 1000, so `answerDigits` has a ready line for each one.

| term | meaning |
|---|---|
| `similarityTable` | suffix match counts for every pair of positions |
| `firstStart` | zero-based start in the first strand, `X - 1` |
| `secondStart` | zero-based start in the second strand, `Y - 1` |
| `regionLength` | segment length, `L` |
| `answerDigits` | finished decimal text plus newline for each answer |
| `answerDigitCount` | byte count of that text |
| `outputBytes` | 256 KiB output block |

A worked trace from the sample follows.

```
first strand    A U G C A A G
second strand   G G A U G C G
query           1 3 4
firstStart      0
secondStart     2
regionLength    4
start cell      similarityTable[0][2] = 4
tail cell       similarityTable[4][6] = 0
answer          4 - 0 = 4
```

The second query uses `similarityTable[5][0] - similarityTable[7][2] = 1 - 0 = 1`.

## Code

**Bulk input and digit scanner.** One read fills a static buffer, and one scan reads a number in place.

```cpp
    size_t inputLength = 0;
    while (inputLength < INPUT_CAPACITY) {
        size_t grabbed = fread(inputBytes + inputLength, 1, INPUT_CAPACITY - inputLength, stdin);
        if (grabbed == 0) break;
        inputLength += grabbed;
    }
    const char* cursor = inputBytes;
    const char* inputEnd = inputBytes + inputLength;

    auto skipBlanks = [&cursor, inputEnd]() {
        while (cursor < inputEnd && static_cast<unsigned char>(*cursor) <= ' ') ++cursor;
    };
    auto nextInteger = [&cursor, inputEnd]() {
        while (cursor < inputEnd && (*cursor < '0' || *cursor > '9')) ++cursor;
        int value = 0;
        while (cursor < inputEnd && *cursor >= '0' && *cursor <= '9') {
            value = value * 10 + (*cursor - '0');
            ++cursor;
        }
        return value;
    };
```

`fread` grabs the whole input in a few large calls. `nextInteger` skips anything that is not a digit, then reads digits until the first non-digit, which makes CRLF, tabs, extra spaces, and a missing final newline harmless.

**Header and suffix table.** The strands stay as pointers into the input, and the table fills from the last cell backwards.

```cpp
    int strandLength = nextInteger();
    skipBlanks();
    const char* firstStrand = cursor;
    cursor += strandLength;
    skipBlanks();
    const char* secondStrand = cursor;
    cursor += strandLength;
    int queryCount = nextInteger();

    for (int firstIndex = strandLength - 1; firstIndex >= 0; --firstIndex) {
        for (int secondIndex = strandLength - 1; secondIndex >= 0; --secondIndex) {
            similarityTable[firstIndex][secondIndex] = static_cast<unsigned short>(
                (firstStrand[firstIndex] == secondStrand[secondIndex])
                + similarityTable[firstIndex + 1][secondIndex + 1]);
        }
    }
```

The characters of both strands are compared byte by byte, so no copy and no alphabet mapping is needed. Each cell reads one neighbour and adds at most one.

**Answer text and query loop.** Every legal answer gets its finished line before the first query runs.

```cpp
    for (int value = 0; value <= MAXIMUM_STRAND_LENGTH; ++value) {
        char reversed[5];
        int length = 0;
        int rest = value;
        if (rest == 0) {
            reversed[length++] = '0';
        }
        while (rest > 0) {
            reversed[length++] = static_cast<char>('0' + rest % 10);
            rest /= 10;
        }
        for (int left = 0, right = length - 1; left < right; ++left, --right) {
            char held = reversed[left];
            reversed[left] = reversed[right];
            reversed[right] = held;
        }
        for (int index = 0; index < length; ++index) answerDigits[value][index] = reversed[index];
        answerDigits[value][length] = '\n';
        answerDigitCount[value] = static_cast<signed char>(length + 1);
    }
```

Digits are produced in reverse order and then flipped, so each line ends with its newline and holds no spare byte.

```cpp
    int outputPosition = 0;
    for (int queryIndex = 0; queryIndex < queryCount; ++queryIndex) {
        int firstStart = nextInteger() - 1;
        int secondStart = nextInteger() - 1;
        int regionLength = nextInteger();
        int answer = static_cast<int>(similarityTable[firstStart][secondStart])
            - static_cast<int>(similarityTable[firstStart + regionLength][secondStart + regionLength]);
        if (outputPosition + 8 > OUTPUT_CAPACITY) {
            fwrite(outputBytes, 1, static_cast<size_t>(outputPosition), stdout);
            outputPosition = 0;
        }
        int pieceLength = answerDigitCount[answer];
        memcpy(outputBytes + outputPosition, answerDigits[answer], static_cast<size_t>(pieceLength));
        outputPosition += pieceLength;
    }
    if (outputPosition > 0) fwrite(outputBytes, 1, static_cast<size_t>(outputPosition), stdout);
```

Each query reads two cells, subtracts, and copies a prepared line. The eight-byte reserve covers the longest possible line, so a block never splits an answer. The final `fwrite` flushes the last block.

## Complexity

| phase | time | space |
|---|---|---|
| input read | one pass over stdin | 32 MiB static buffer |
| suffix table | one step per position pair | 2 bytes per cell |
| answer text | one step per legal answer | 1001 short lines |
| queries | two cells and one subtraction | 256 KiB output block |

| measure | Big O |
|---|---|
| time | O(N² + Q) |
| space | O(N²) |

`N` is `strandLength` and `Q` is `queryCount`. Direct comparison costs O(Q·N), while the shared table answers each query in constant time. The square term stays small because `N` never passes 1000.
