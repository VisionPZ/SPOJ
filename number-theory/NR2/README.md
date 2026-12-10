# NR2 — Bhagat The Bit Man (SPOJ)

<https://www.spoj.com/problems/NR2/>

## Problem

The input is one list of admission numbers. Every pair of numbers is combined with XOR. The task asks for the bitwise OR of all those pair results.

Put another way: print every bit where two numbers in the list disagree.

The first line holds the count N. The next N lines hold one number each. One integer goes to the output.

| item | bound |
|---|---|
| number count N | 2 to 1000000 |
| each number | 0 to 1000000000000000000 |
| judge limit | 1000 ms, 1536 MB |

The count reaches one million, so the reader must consume the whole input in one buffered pass.

Sample input:

```
3
10
15
17
```

Sample output:

```
31
```

The three pair XOR values are 5, 27 and 30, and their OR is 31.

## Idea

A bit shows up in the answer when the list holds both a zero and a one at that position. Take the OR of the whole list to find bits that appear at least once. Take the AND of the whole list to find bits that appear in every number. The answer is the OR with the constant AND bits cleared, written as `unionBits ^ intersectionBits`.

The scan keeps two accumulators and updates both for each number. That is one pass and two bitwise operations per item. Enumerating pairs would build a quadratic number of XOR values.

## Why It Works

1. Bit b of a pair XOR is 1 exactly when the two numbers differ at b.
2. Some pair differs at b exactly when at least one number has a 0 and at least one number has a 1 at b.
3. Bit b of the list OR is 1 when at least one number has a 1 at b.
4. Bit b of the list AND is 0 when at least one number has a 0 at b.
5. So bit b varies in the list exactly when it is set in `unionBits` and clear in `intersectionBits`.
6. The XOR of the two accumulators keeps precisely those varying bits.

The main terms:

| term | meaning |
|---|---|
| `numberCount` | how many numbers the input holds |
| `unionBits` | bitwise OR of every number read |
| `intersectionBits` | bitwise AND of every number read |
| `currentNumber` | the number being folded into both accumulators |
| `readCount` | how many numbers the scanner returned |

A script trace of the sample in binary:

```
numbers           01010 01111 10001
unionBits         11111 = 31
intersectionBits  00000 = 0
answer            11111 = 31
```

Bit 0 of `intersectionBits` is clear because 10 is even. The trace agrees with the sample answer 31.

## Code

**Buffered reader.** Bytes arrive in one mebibyte blocks, and the scanner walks them without a per-line allocation.

```cpp
constexpr std::size_t inputChunkBytes = 1u << 20;
constexpr std::size_t outputChunkBytes = 1u << 17;

char inputChunk[inputChunkBytes];
std::size_t inputLength = 0;
std::size_t inputOffset = 0;

inline int nextInputByte() {
    if (inputOffset == inputLength) {
        inputLength = std::fread(inputChunk, 1, inputChunkBytes, stdin);
        inputOffset = 0;
        if (inputLength == 0) {
            return -1;
        }
    }
    return static_cast<unsigned char>(inputChunk[inputOffset++]);
}

inline bool readUnsignedValue(unsigned long long &target) {
    int symbol = nextInputByte();
    while (symbol != -1 && (symbol < '0' || symbol > '9')) {
        symbol = nextInputByte();
    }
    if (symbol == -1) {
        return false;
    }
    unsigned long long value = 0;
    while (symbol >= '0' && symbol <= '9') {
        value = value * 10u + static_cast<unsigned long long>(symbol - '0');
        symbol = nextInputByte();
    }
    target = value;
    return true;
}
```

Spaces, tabs, blank lines and carriage returns all read as separators. A value ends at the first non-digit byte, so the line layout does not matter.

**Buffered writer.** The single result is formatted by hand into a 128 KiB block, with no temporary string.

```cpp
char outputChunk[outputChunkBytes];
std::size_t outputLength = 0;

inline void flushOutput() {
    if (outputLength != 0) {
        std::fwrite(outputChunk, 1, outputLength, stdout);
        outputLength = 0;
    }
}

inline void appendOutputByte(char symbol) {
    if (outputLength == outputChunkBytes) {
        flushOutput();
    }
    outputChunk[outputLength++] = symbol;
}

void appendOutputNumber(unsigned long long value) {
    char decimalDigits[24];
    std::size_t digitCount = 0;
    do {
        decimalDigits[digitCount++] = static_cast<char>('0' + value % 10u);
        value /= 10u;
    } while (value != 0);
    while (digitCount != 0) {
        appendOutputByte(decimalDigits[--digitCount]);
    }
}
```

**Single sweep and answer.** Each number updates the two accumulators, then one XOR closes the task.

```cpp
int main() {
    unsigned long long numberCount = 0;
    if (!readUnsignedValue(numberCount)) {
        std::fputc('\n', stdout);
        return 0;
    }
    unsigned long long unionBits = 0;
    unsigned long long intersectionBits = ~0ull;
    unsigned long long currentNumber = 0;
    unsigned long long readCount = 0;
    for (unsigned long long index = 0; index < numberCount; ++index) {
        if (!readUnsignedValue(currentNumber)) {
            break;
        }
        unionBits |= currentNumber;
        intersectionBits &= currentNumber;
        ++readCount;
    }
    if (readCount == 0) {
        unionBits = 0;
        intersectionBits = 0;
    }
    appendOutputNumber(unionBits ^ intersectionBits);
    appendOutputByte('\n');
    flushOutput();
    return 0;
}
```

`intersectionBits` starts as all ones, so the first number becomes the AND. When no number is present, both accumulators reset to zero and the answer is 0.

## Complexity

One pass over the bytes, two bitwise operations per number, one printed line.

| phase | time | space |
|---|---|---|
| input read | one pass over the input bytes | one 1 MiB block |
| bitwise sweep | one OR and one AND per number | four 64-bit words |
| output | at most 20 bytes | one 128 KiB block |

| measure | Big O |
|---|---|
| time | O(N) |
| space | O(1) |

Pair enumeration would take O(N^2) time, while this sweep stays linear in the count.
