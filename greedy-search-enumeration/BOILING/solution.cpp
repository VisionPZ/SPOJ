#include <cstddef>
#include <cstdio>
#include <vector>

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
