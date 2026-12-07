# FRONT — Front (SPOJ)

<https://www.spoj.com/problems/FRONT/>

## Problem

Count the soldiers that sit on the frontline: no other soldier lies at the same or a larger x and the same or a larger y. A soldier disappears from the frontline when another one covers both coordinates.

Input starts with the soldier count. Each later line gives one coordinate pair, and x values arrive in ascending order. No two soldiers share a position.

Output one integer, the number of frontline soldiers.

| item | bound |
|---|---|
| soldiers N | 1 to 1000000 |
| coordinate value | 0 to 1000000000 |
| coordinate pairs | distinct |
| order | x ascending in the input |
| judge limit | 1000 ms, 1536 MB |

The x order lets one right-to-left pass replace a comparison of every pair.

Sample input:

```
6
0 1
1 5
3 5
3 2
4 4
5 1
```

Sample output:

```
3
```

## Idea

Walk the soldiers from the right end, like reading a skyline from its last peak. Soldiers with equal x form one group, and only the tallest soldier in a group can survive, because the shorter ones in the same column are covered by the taller one. A group joins the frontline when its tallest y beats every y already seen at larger x. The best height to the right lives in one variable, so the sweep needs no second array.

The program reads the whole stream in blocks, scans integers in place, and checks that x is ascending. If a later x is smaller than the one before it, a `std::sort` by x restores the order before the sweep. The scanner also accepts a leading minus sign, so negative coordinates parse without a special path.

## Why It Works

1. A soldier is hidden exactly when another soldier with x at least as large has y at least as large.
2. Inside one x group those soldiers cover each other, so only the largest y in the group can be frontline.
3. That largest y is frontline exactly when it is larger than the best y from every group to its right.
4. A right-to-left sweep visits groups in order of decreasing x, so `bestRightHeight` holds the best y of every group already passed.
5. A sort by x applies rule 4 to input whose x order is broken.

| term | meaning |
|---|---|
| `groupX` | x coordinate shared by the current group |
| `groupHeight` | largest y inside the current group |
| `bestRightHeight` | largest y among groups already scanned |
| `frontlineCount` | number of groups that beat the remembered height |
| `orderedByX` | false when a later x is smaller than an earlier x |

Worked example on the sample:

```
x=5 group height 1, bestRightHeight -1 -> frontline
x=4 group height 4, bestRightHeight 1 -> frontline
x=3 group height 5, bestRightHeight 4 -> frontline
x=1 group height 5, bestRightHeight 5 -> hidden
x=0 group height 1, bestRightHeight 5 -> hidden
total frontline = 3
```

The trace matches the three soldiers named in the sample.

## Code

**Bulk input and the integer scanner.** One growing buffer takes the whole stream, and `nextInteger` reads values in place.

```cpp
static char *inputData = nullptr;
static size_t inputLength = 0;
static size_t inputCursor = 0;

static void loadInput() {
    size_t capacity = 1u << 21;
    inputData = static_cast<char *>(std::malloc(capacity));
    if (inputData == nullptr) {
        std::exit(1);
    }
    for (;;) {
        if (inputLength == capacity) {
            capacity *= 2;
            char *grown = static_cast<char *>(std::realloc(inputData, capacity));
            if (grown == nullptr) {
                std::exit(1);
            }
            inputData = grown;
        }
        size_t got = std::fread(inputData + inputLength, 1, capacity - inputLength, stdin);
        if (got == 0) {
            break;
        }
        inputLength += got;
    }
}

static int nextInteger() {
    while (inputCursor < inputLength &&
           (inputData[inputCursor] < '0' || inputData[inputCursor] > '9') &&
           inputData[inputCursor] != '-') {
        ++inputCursor;
    }
    bool negative = false;
    if (inputCursor < inputLength && inputData[inputCursor] == '-') {
        negative = true;
        ++inputCursor;
    }
    long long value = 0;
    while (inputCursor < inputLength &&
           inputData[inputCursor] >= '0' && inputData[inputCursor] <= '9') {
        value = value * 10 + (inputData[inputCursor] - '0');
        ++inputCursor;
    }
    return negative ? static_cast<int>(-value) : static_cast<int>(value);
}
```

The loop doubles the buffer when it fills, so bytes arrive in blocks, not per line. The scanner skips every byte that is not a digit or a minus sign, so blank lines, tabs and carriage returns cost nothing. A minus sign sets `negative`, so negative coordinates parse. The value is built in `long long` and narrowed to `int` at the end.

**Buffered output.** The single answer goes through a 128 KiB byte buffer.

```cpp
static char outputData[1u << 17];
static size_t outputLength = 0;

static void flushOutput() {
    if (outputLength > 0) {
        std::fwrite(outputData, 1, outputLength, stdout);
        outputLength = 0;
    }
}

static void writeInteger(long long value) {
    if (outputLength + 32 > sizeof(outputData)) {
        flushOutput();
    }
    char digits[24];
    int digitCount = 0;
    bool negative = value < 0;
    unsigned long long magnitude = negative
        ? static_cast<unsigned long long>(-value)
        : static_cast<unsigned long long>(value);
    if (magnitude == 0) {
        digits[digitCount++] = '0';
    }
    while (magnitude > 0) {
        digits[digitCount++] = static_cast<char>('0' + magnitude % 10);
        magnitude /= 10;
    }
    if (negative) {
        digits[digitCount++] = '-';
    }
    while (digitCount > 0) {
        outputData[outputLength++] = digits[--digitCount];
    }
    outputData[outputLength++] = '\n';
}
```

`writeInteger` builds the digits from the back, writes the sign when needed, and appends one newline. `flushOutput` calls `fwrite` once, so no heap allocation happens per number.

**Order check and right-to-left sweep.** `main` reads the pairs, repairs the order when needed, and counts the groups that beat the remembered height.

```cpp
int main() {
    loadInput();
    int soldierCount = nextInteger();
    if (soldierCount <= 0) {
        writeInteger(0);
        flushOutput();
        return 0;
    }
    Soldier *soldiers = static_cast<Soldier *>(
        std::malloc(sizeof(Soldier) * static_cast<size_t>(soldierCount)));
    if (soldiers == nullptr) {
        std::exit(1);
    }
    bool orderedByX = true;
    for (int index = 0; index < soldierCount; ++index) {
        soldiers[index].coordX = nextInteger();
        soldiers[index].coordY = nextInteger();
        if (index > 0 && soldiers[index].coordX < soldiers[index - 1].coordX) {
            orderedByX = false;
        }
    }
    if (!orderedByX) {
        std::sort(soldiers, soldiers + soldierCount,
                  [](const Soldier &left, const Soldier &right) {
                      return left.coordX < right.coordX;
                  });
    }
    long long frontlineCount = 0;
    int bestRightHeight = INT_MIN;
    int scanIndex = soldierCount - 1;
    while (scanIndex >= 0) {
        int groupX = soldiers[scanIndex].coordX;
        int groupHeight = INT_MIN;
        while (scanIndex >= 0 && soldiers[scanIndex].coordX == groupX) {
            if (soldiers[scanIndex].coordY > groupHeight) {
                groupHeight = soldiers[scanIndex].coordY;
            }
            --scanIndex;
        }
        if (groupHeight > bestRightHeight) {
            ++frontlineCount;
            bestRightHeight = groupHeight;
        }
    }
    writeInteger(frontlineCount);
    flushOutput();
    std::free(soldiers);
    return 0;
}
```

The read loop records both coordinates and clears `orderedByX` at the first drop in x. The optional `std::sort` puts equal x values next to each other, and the inner loop consumes a whole group at once. The height comparison is strict, so a tie with a larger x hides the left group.

## Complexity

| phase | time | space |
|---|---|---|
| input read | one pass over the input bytes | one input buffer |
| order check | one pass over x values | constant |
| fallback sort | O(N log N) when x is unordered | the soldier array |
| sweep | one pass from right to left | the soldier array |
| output | one line | 128 KiB buffer |

| measure | Big O |
|---|---|
| time | O(N) for ordered input, O(N log N) after a fallback sort |
| space | O(N) for the coordinate pairs |

Checking every pair would cost O(N squared), which is too large for a million soldiers. The sweep keeps only the best height to the right of each group.
