# BOILING — Boiling Vegetables (SPOJ)

<https://www.spoj.com/problems/BOILING/>

## Problem

You start with N vegetable pieces of given positive integer weights. You may cut any piece into two smaller pieces of positive weights that sum to the original weight. Find the fewest cuts so the smallest piece divided by the largest piece is strictly greater than T.

The input starts with a decimal threshold T and an integer N, followed by N integer weights. The output is a single integer giving the minimum number of cuts.

The table below lists the input bounds and judge limits.

| item | bound |
| --- | --- |
| threshold T | 0.5 < T < 1, two decimal digits |
| pieces N | 1 to 1000 |
| weight | positive integer below 1000000 |
| answer | non-negative integer below 500 |
| judge limit | 1000 ms, 1536 MB |

The answer is identical for ratio T and ratio T + 0.0001.

Sample input:

```
0.99 3
2000 3000 4000
```

Sample output:

```
6
```

## Idea

Always cut the tallest piece into one more equal share, like trimming the highest bar on a chart until every bar matches within ratio T. This greedy algorithm (a rule that takes the best local step at each move) uses a max-heap to find the largest piece in O(log N) time per cut. Checking every cut sequence or sweeping every candidate target weight takes far more work.

The greedy loop finds the exact minimum in O(N + K log N) time, where K is the number of cuts.

## Why It Works

1. Splitting one original weight into `parts` equal shares keeps the smallest share high and the largest share low.
2. Any uneven split of those `parts` shares leaves the ratio worse than or equal to an equal split.
3. Let `minWeight / minParts` be the smallest current piece and `maxWeight / maxParts` be the largest.
4. While the current ratio is at most T, leaving any maximum piece untouched guarantees the final ratio stays at most T.
5. Every valid solution starting from the current state must raise `parts` by at least one for every piece tied at the maximum.
6. Raising the maximum piece count by one never removes a valid optimal completion.
7. Exact 64-bit cross-multiplication avoids floating-point rounding errors on every comparison.
8. Two 32-bit unsigned numbers split into 16-bit halves produce an exact 64-bit product in standard C++98.

The table below maps each term in the program to its role.

| term | meaning |
| --- | --- |
| `threshold` | exact fraction `numerator / denominator` representing T |
| `heap` | binary max-heap storing `(weight, parts)` for each original piece |
| `minWeight`, `minParts` | fraction for the smallest current piece |
| `cutCount` | total cuts performed so far |
| `Uint64` | pair of 32-bit words `(high, low)` holding an exact 64-bit product |

For input `T = 0.80` and weights `1000` and `1400`, the heap runs three cuts.

| step | pieces `(weight, parts, size)` | min | max | ratio |
| --- | --- | --- | --- | --- |
| 0 | `(1000, 1, 1000.00), (1400, 1, 1400.00)` | 1000.00 | 1400.00 | 0.7143 |
| 1 | `(1000, 1, 1000.00), (1400, 2, 700.00)` | 700.00 | 1000.00 | 0.7000 |
| 2 | `(1000, 2, 500.00), (1400, 2, 700.00)` | 500.00 | 700.00 | 0.7143 |
| 3 | `(1000, 2, 500.00), (1400, 3, 466.67)` | 466.67 | 500.00 | 0.9333 |

At step 3 the ratio reaches `0.9333`, which beats `0.80`, so the program prints `3`.

## Code

**Exact 64-bit comparison.** These helpers multiply two 32-bit numbers without losing any bits.

```cpp
struct Uint64 {
    unsigned int high;
    unsigned int low;
};

struct Threshold {
    unsigned int numerator;
    unsigned int denominator;
};

struct Piece {
    unsigned int weight;
    unsigned int parts;
};

static Uint64 multiply32(unsigned int left, unsigned int right) {
    unsigned int leftLow = left & 65535u;
    unsigned int leftHigh = left >> 16;
    unsigned int rightLow = right & 65535u;
    unsigned int rightHigh = right >> 16;
    unsigned int partLow = leftLow * rightLow;
    unsigned int crossOne = leftLow * rightHigh;
    unsigned int crossTwo = leftHigh * rightLow;
    unsigned int partHigh = leftHigh * rightHigh;
    unsigned int mid = (partLow >> 16) + (crossOne & 65535u) + (crossTwo & 65535u);
    Uint64 product;
    product.low = (partLow & 65535u) | (mid << 16);
    product.high = partHigh + (crossOne >> 16) + (crossTwo >> 16) + (mid >> 16);
    return product;
}

static bool isProductLess(unsigned int leftA, unsigned int leftB,
                          unsigned int rightA, unsigned int rightB) {
    Uint64 leftProduct = multiply32(leftA, leftB);
    Uint64 rightProduct = multiply32(rightA, rightB);
    if (leftProduct.high != rightProduct.high) {
        return leftProduct.high < rightProduct.high;
    }
    return leftProduct.low < rightProduct.low;
}

static bool isProductGreater(unsigned int leftA, unsigned int leftB,
                             unsigned int rightA, unsigned int rightB) {
    Uint64 leftProduct = multiply32(leftA, leftB);
    Uint64 rightProduct = multiply32(rightA, rightB);
    if (leftProduct.high != rightProduct.high) {
        return leftProduct.high > rightProduct.high;
    }
    return leftProduct.low > rightProduct.low;
}

static bool isPieceSmaller(const Piece& left, const Piece& right) {
    return isProductLess(left.weight, right.parts, right.weight, left.parts);
}
```

Splitting into 16-bit halves keeps every intermediate sum inside 32 bits.
The cross-multiplication avoids floating-point rounding and 64-bit extension warnings.
Each comparison runs in O(1) time.

**Binary max-heap restore.** `siftDown` restores heap order after building the heap or incrementing the root piece count.

```cpp
static void siftDown(std::vector<Piece>& heap, std::size_t rootIndex) {
    std::size_t heapSize = heap.size();
    while (true) {
        std::size_t leftIndex = rootIndex * 2u + 1u;
        if (leftIndex >= heapSize) {
            break;
        }
        std::size_t largestIndex = leftIndex;
        std::size_t rightIndex = leftIndex + 1u;
        if (rightIndex < heapSize && isPieceSmaller(heap[leftIndex], heap[rightIndex])) {
            largestIndex = rightIndex;
        }
        if (!isPieceSmaller(heap[rootIndex], heap[largestIndex])) {
            break;
        }
        Piece saved = heap[rootIndex];
        heap[rootIndex] = heap[largestIndex];
        heap[largestIndex] = saved;
        rootIndex = largestIndex;
    }
}
```

The child index loop stops when `leftIndex` reaches `heapSize`.
Comparing exact fractions picks the larger child with no overflow risk.
Each call takes O(log N) time.

**Bulk input and output.** The reader loads stdin in 64 KiB chunks and parses tokens from memory.

```cpp
static std::vector<char> readAllStdin() {
    enum { readChunkBytes = 65536 };
    std::vector<char> inputData;
    char chunk[readChunkBytes];
    for (;;) {
        std::size_t bytesRead = std::fread(chunk, 1, readChunkBytes, stdin);
        if (bytesRead == 0) {
            break;
        }
        inputData.insert(inputData.end(), chunk, chunk + bytesRead);
    }
    return inputData;
}

static Threshold readThreshold(const std::vector<char>& inputData, std::size_t& scanPos) {
    std::size_t dataLength = inputData.size();
    while (scanPos < dataLength &&
           !((inputData[scanPos] >= '0' && inputData[scanPos] <= '9') || inputData[scanPos] == '.')) {
        ++scanPos;
    }
    unsigned int numerator = 0u;
    unsigned int denominator = 1u;
    while (scanPos < dataLength && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
        numerator = numerator * 10u + static_cast<unsigned int>(inputData[scanPos] - '0');
        ++scanPos;
    }
    if (scanPos < dataLength && inputData[scanPos] == '.') {
        ++scanPos;
        while (scanPos < dataLength && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
            if (denominator < 1000000u) {
                numerator = numerator * 10u + static_cast<unsigned int>(inputData[scanPos] - '0');
                denominator *= 10u;
            }
            ++scanPos;
        }
    }
    while (denominator > 1u && numerator % 10u == 0u && denominator % 10u == 0u) {
        numerator /= 10u;
        denominator /= 10u;
    }
    Threshold threshold;
    threshold.numerator = numerator;
    threshold.denominator = denominator;
    return threshold;
}

static unsigned int readUnsigned(const std::vector<char>& inputData, std::size_t& scanPos) {
    std::size_t dataLength = inputData.size();
    while (scanPos < dataLength && (inputData[scanPos] < '0' || inputData[scanPos] > '9')) {
        ++scanPos;
    }
    unsigned int value = 0u;
    while (scanPos < dataLength && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
        value = value * 10u + static_cast<unsigned int>(inputData[scanPos] - '0');
        ++scanPos;
    }
    return value;
}

static void writeResult(unsigned int cutCount) {
    enum { outputBufferBytes = 64 };
    char outputBuffer[outputBufferBytes];
    char digits[32];
    std::size_t digitCount = 0u;
    if (cutCount == 0u) {
        digits[digitCount++] = '0';
    } else {
        while (cutCount > 0u) {
            digits[digitCount++] = static_cast<char>('0' + (cutCount % 10u));
            cutCount /= 10u;
        }
    }
    std::size_t outputLength = 0u;
    while (digitCount > 0u) {
        outputBuffer[outputLength++] = digits[--digitCount];
    }
    outputBuffer[outputLength++] = '\n';
    std::fwrite(outputBuffer, 1, outputLength, stdout);
}
```

`readThreshold` strips trailing fractional zeros so `0.80` and `0.8` produce the same fraction.
Using `fread` and `fwrite` avoids stream synchronization overhead.
Parsing walks the input buffer once in O(bytes) time.

**Greedy cut loop.** `main` builds the heap, tracks the minimum share, and cuts the maximum until the ratio exceeds T.

```cpp
int main() {
    std::vector<char> inputData = readAllStdin();
    std::size_t scanPos = 0u;
    Threshold threshold = readThreshold(inputData, scanPos);
    unsigned int pieceCount = readUnsigned(inputData, scanPos);
    if (pieceCount == 0u) {
        writeResult(0u);
        return 0;
    }

    std::vector<Piece> heap(pieceCount);
    unsigned int minWeight = 0u;
    unsigned int minParts = 1u;
    for (unsigned int pieceIndex = 0u; pieceIndex < pieceCount; ++pieceIndex) {
        unsigned int weight = readUnsigned(inputData, scanPos);
        heap[pieceIndex].weight = weight;
        heap[pieceIndex].parts = 1u;
        if (pieceIndex == 0u || weight < minWeight) {
            minWeight = weight;
        }
    }

    std::size_t heapIndex = heap.size() / 2u;
    while (heapIndex > 0u) {
        --heapIndex;
        siftDown(heap, heapIndex);
    }

    unsigned int cutCount = 0u;
    while (!isProductGreater(threshold.denominator * heap[0].parts, minWeight,
                             threshold.numerator * minParts, heap[0].weight)) {
        ++heap[0].parts;
        ++cutCount;
        if (isProductLess(heap[0].weight, minParts, minWeight, heap[0].parts)) {
            minWeight = heap[0].weight;
            minParts = heap[0].parts;
        }
        siftDown(heap, 0u);
    }

    writeResult(cutCount);
    return 0;
}
```

The heap build decrements `heapIndex` before calling `siftDown` to avoid unsigned underflow.
The stopping check multiplies `denominator * maxParts * minWeight > numerator * minParts * maxWeight`.
The loop executes at most K times, taking O(K log N) total time.

## Complexity

The table below gives the cost of each phase, where K is the final cut count.

| phase | time | space |
| --- | --- | --- |
| input read and scan | O(N) | O(input bytes) |
| heap construction | O(N) | O(N) |
| greedy cuts | O(K log N) | O(1) extra |
| output write | O(1) | O(1) |

The table below summarizes the total asymptotic bounds.

| measure | Big O |
| --- | --- |
| time | O(N + K log N) |
| space | O(N) |

A candidate sweep over all original weights and target part counts runs in O(N² × 500) worst-case time.

One linear heap build and at most 499 heap updates finish the entire problem in linear-logarithmic time.
