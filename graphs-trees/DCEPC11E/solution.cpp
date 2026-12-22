#include <cstddef>
#include <cstdio>
#include <cstring>
#include <vector>

namespace {

const std::size_t IO_BUFFER_BYTES = 1U << 18;
const int DIGIT_BASE = 10;
const int MAX_OLD_NODES = 18;
const unsigned long HALF_BASE = 1000000000UL;
const unsigned long MAX_DIGIT_SPLIT = 9;

class FastScanner {
public:
    FastScanner() : buffer_(IO_BUFFER_BYTES), readPos_(0), readEnd_(0) {}

    bool nextInt(int& outputValue) {
        int currentByte = nextByte();
        while (currentByte != EOF && currentByte <= ' ') {
            currentByte = nextByte();
        }
        if (currentByte == EOF) {
            return false;
        }
        bool isNegative = false;
        if (currentByte == '-') {
            isNegative = true;
            currentByte = nextByte();
        }
        int parsed = 0;
        while (currentByte >= '0' && currentByte <= '9') {
            parsed = parsed * 10 + (currentByte - '0');
            currentByte = nextByte();
        }
        outputValue = isNegative ? -parsed : parsed;
        return true;
    }

private:
    std::vector<char> buffer_;
    std::size_t readPos_;
    std::size_t readEnd_;

    int nextByte() {
        if (readPos_ >= readEnd_) {
            readEnd_ = std::fread(&buffer_[0], 1, IO_BUFFER_BYTES, stdin);
            readPos_ = 0;
            if (readEnd_ == 0) {
                return EOF;
            }
        }
        return static_cast<unsigned char>(buffer_[readPos_++]);
    }
};

struct BigNumber {
    unsigned long highPart;
    unsigned long lowPart;
};

class FastWriter {
public:
    FastWriter() : buffer_(IO_BUFFER_BYTES), writePos_(0) {}

    ~FastWriter() {
        flush();
    }

    void writeMinusOne() {
        ensureSpace(4);
        buffer_[writePos_++] = '-';
        buffer_[writePos_++] = '1';
        buffer_[writePos_++] = '\n';
    }

    void writeBigNumber(const BigNumber& value) {
        ensureSpace(24);
        if (value.highPart > 0UL) {
            writeUnsigned(value.highPart);
            writeNineDigits(value.lowPart);
        } else {
            writeUnsigned(value.lowPart);
        }
        buffer_[writePos_++] = '\n';
    }

    void flush() {
        if (writePos_ > 0) {
            std::fwrite(&buffer_[0], 1, writePos_, stdout);
            writePos_ = 0;
        }
    }

private:
    std::vector<char> buffer_;
    std::size_t writePos_;

    void ensureSpace(std::size_t needed) {
        if (writePos_ + needed > IO_BUFFER_BYTES) {
            flush();
        }
    }

    void writeUnsigned(unsigned long number) {
        char digits[16];
        int digitCount = 0;
        if (number == 0UL) {
            buffer_[writePos_++] = '0';
            return;
        }
        while (number > 0UL) {
            digits[digitCount++] = static_cast<char>('0' + (number % 10UL));
            number /= 10UL;
        }
        while (digitCount > 0) {
            buffer_[writePos_++] = digits[--digitCount];
        }
    }

    void writeNineDigits(unsigned long number) {
        char digits[9];
        for (int idx = 8; idx >= 0; --idx) {
            digits[idx] = static_cast<char>('0' + (number % 10UL));
            number /= 10UL;
        }
        for (int idx = 0; idx < 9; ++idx) {
            buffer_[writePos_++] = digits[idx];
        }
    }
};

BigNumber digitsToBigNumber(const int digits[], int nodeCount) {
    BigNumber value;
    value.highPart = 0UL;
    value.lowPart = 0UL;
    int splitPoint = nodeCount > static_cast<int>(MAX_DIGIT_SPLIT)
        ? nodeCount - static_cast<int>(MAX_DIGIT_SPLIT)
        : 0;
    for (int idx = 0; idx < splitPoint; ++idx) {
        value.highPart = value.highPart * 10UL + static_cast<unsigned long>(digits[idx]);
    }
    for (int idx = splitPoint; idx < nodeCount; ++idx) {
        value.lowPart = value.lowPart * 10UL + static_cast<unsigned long>(digits[idx]);
    }
    return value;
}

BigNumber absDifference(const BigNumber& first, const BigNumber& second) {
    bool firstGreater = (first.highPart > second.highPart) ||
                        (first.highPart == second.highPart && first.lowPart >= second.lowPart);
    const BigNumber& larger = firstGreater ? first : second;
    const BigNumber& smaller = firstGreater ? second : first;
    BigNumber diff;
    if (larger.lowPart >= smaller.lowPart) {
        diff.lowPart = larger.lowPart - smaller.lowPart;
        diff.highPart = larger.highPart - smaller.highPart;
    } else {
        diff.lowPart = larger.lowPart + HALF_BASE - smaller.lowPart;
        diff.highPart = larger.highPart - smaller.highPart - 1UL;
    }
    return diff;
}

bool isSmaller(const BigNumber& first, const BigNumber& second) {
    return first.highPart < second.highPart ||
           (first.highPart == second.highPart && first.lowPart < second.lowPart);
}

bool canComplete(const int digitCount[DIGIT_BASE],
                 const int forbiddenCount[DIGIT_BASE],
                 int remainingPositions) {
    for (int digit = 0; digit < DIGIT_BASE; ++digit) {
        if (digitCount[digit] + forbiddenCount[digit] > remainingPositions) {
            return false;
        }
    }
    return true;
}

bool buildClosestCandidate(const int oldDigits[],
                           const int forbiddenDigits[],
                           const int initialDigitCount[DIGIT_BASE],
                           const int initialForbiddenCount[DIGIT_BASE],
                           int nodeCount,
                           int maxMatchLength,
                           bool seekHigher,
                           int candidateDigits[]) {
    int prefixDigitCount[MAX_OLD_NODES + 1][DIGIT_BASE];
    int prefixForbiddenCount[MAX_OLD_NODES + 1][DIGIT_BASE];
    std::memcpy(prefixDigitCount[0], initialDigitCount, sizeof(prefixDigitCount[0]));
    std::memcpy(prefixForbiddenCount[0], initialForbiddenCount, sizeof(prefixForbiddenCount[0]));
    for (int pos = 0; pos < maxMatchLength; ++pos) {
        std::memcpy(prefixDigitCount[pos + 1], prefixDigitCount[pos], sizeof(prefixDigitCount[0]));
        std::memcpy(prefixForbiddenCount[pos + 1], prefixForbiddenCount[pos], sizeof(prefixForbiddenCount[0]));
        --prefixDigitCount[pos + 1][oldDigits[pos]];
        if (forbiddenDigits[pos] >= 0) {
            --prefixForbiddenCount[pos + 1][forbiddenDigits[pos]];
        }
    }

    for (int prefixLen = maxMatchLength; prefixLen >= 0; --prefixLen) {
        if (prefixLen >= nodeCount) {
            continue;
        }
        int remainingPositions = nodeCount - prefixLen - 1;
        int remDigitCount[DIGIT_BASE];
        int remForbiddenCount[DIGIT_BASE];
        std::memcpy(remDigitCount, prefixDigitCount[prefixLen], sizeof(remDigitCount));
        std::memcpy(remForbiddenCount, prefixForbiddenCount[prefixLen], sizeof(remForbiddenCount));
        if (forbiddenDigits[prefixLen] >= 0) {
            --remForbiddenCount[forbiddenDigits[prefixLen]];
        }

        int step = seekHigher ? 1 : -1;
        int startDigit = oldDigits[prefixLen] + step;
        int chosenDigit = -1;
        for (int digit = startDigit; digit >= 0 && digit < DIGIT_BASE; digit += step) {
            if (digit == forbiddenDigits[prefixLen] || remDigitCount[digit] <= 0) {
                continue;
            }
            --remDigitCount[digit];
            if (canComplete(remDigitCount, remForbiddenCount, remainingPositions)) {
                chosenDigit = digit;
                break;
            }
            ++remDigitCount[digit];
        }
        if (chosenDigit < 0) {
            continue;
        }

        for (int pos = 0; pos < prefixLen; ++pos) {
            candidateDigits[pos] = oldDigits[pos];
        }
        candidateDigits[prefixLen] = chosenDigit;

        int fillStart = seekHigher ? 0 : DIGIT_BASE - 1;
        for (int pos = prefixLen + 1; pos < nodeCount; ++pos) {
            --remainingPositions;
            if (forbiddenDigits[pos] >= 0) {
                --remForbiddenCount[forbiddenDigits[pos]];
            }
            for (int digit = fillStart; digit >= 0 && digit < DIGIT_BASE; digit += step) {
                if (digit == forbiddenDigits[pos] || remDigitCount[digit] <= 0) {
                    continue;
                }
                --remDigitCount[digit];
                if (canComplete(remDigitCount, remForbiddenCount, remainingPositions)) {
                    candidateDigits[pos] = digit;
                    break;
                }
                ++remDigitCount[digit];
            }
        }
        return true;
    }
    return false;
}

int findRootIndex(const std::vector<char>& hasParent, int nodeCount) {
    for (int idx = 0; idx < nodeCount; ++idx) {
        if (!hasParent[idx]) {
            return idx;
        }
    }
    return 0;
}

void solveCase(FastScanner& scanner, FastWriter& writer) {
    int oldNodeCount = 0;
    int resNodeCount = 0;
    if (!scanner.nextInt(oldNodeCount) || !scanner.nextInt(resNodeCount)) {
        return;
    }

    int oldValues[MAX_OLD_NODES];
    int oldLeft[MAX_OLD_NODES];
    int oldRight[MAX_OLD_NODES];
    std::vector<char> oldHasParent(static_cast<std::size_t>(oldNodeCount), 0);
    for (int idx = 0; idx < oldNodeCount; ++idx) {
        scanner.nextInt(oldValues[idx]);
    }
    for (int idx = 0; idx < oldNodeCount; ++idx) {
        scanner.nextInt(oldLeft[idx]);
        scanner.nextInt(oldRight[idx]);
        if (oldLeft[idx] >= 0 && oldLeft[idx] < oldNodeCount) {
            oldHasParent[static_cast<std::size_t>(oldLeft[idx])] = 1;
        }
        if (oldRight[idx] >= 0 && oldRight[idx] < oldNodeCount) {
            oldHasParent[static_cast<std::size_t>(oldRight[idx])] = 1;
        }
    }

    std::vector<int> resValues(static_cast<std::size_t>(resNodeCount), 0);
    std::vector<int> resLeft(static_cast<std::size_t>(resNodeCount), -1);
    std::vector<int> resRight(static_cast<std::size_t>(resNodeCount), -1);
    std::vector<char> resHasParent(static_cast<std::size_t>(resNodeCount), 0);
    for (int idx = 0; idx < resNodeCount; ++idx) {
        scanner.nextInt(resValues[static_cast<std::size_t>(idx)]);
    }
    for (int idx = 0; idx < resNodeCount; ++idx) {
        int leftChild = -1;
        int rightChild = -1;
        scanner.nextInt(leftChild);
        scanner.nextInt(rightChild);
        resLeft[static_cast<std::size_t>(idx)] = leftChild;
        resRight[static_cast<std::size_t>(idx)] = rightChild;
        if (leftChild >= 0 && leftChild < resNodeCount) {
            resHasParent[static_cast<std::size_t>(leftChild)] = 1;
        }
        if (rightChild >= 0 && rightChild < resNodeCount) {
            resHasParent[static_cast<std::size_t>(rightChild)] = 1;
        }
    }

    int oldRoot = findRootIndex(oldHasParent, oldNodeCount);
    int resRoot = resNodeCount > 0 ? findRootIndex(resHasParent, resNodeCount) : -1;

    int oldQueue[MAX_OLD_NODES];
    int resQueue[MAX_OLD_NODES];
    int oldDigits[MAX_OLD_NODES];
    int forbiddenDigits[MAX_OLD_NODES];
    int head = 0;
    int tail = 0;
    oldQueue[tail] = oldRoot;
    resQueue[tail] = resRoot;
    ++tail;

    while (head < tail) {
        int oldNode = oldQueue[head];
        int resNode = resQueue[head];
        oldDigits[head] = oldValues[oldNode];
        forbiddenDigits[head] = resNode >= 0 ? resValues[static_cast<std::size_t>(resNode)] : -1;
        ++head;

        int nextOldLeft = oldLeft[oldNode];
        if (nextOldLeft >= 0 && nextOldLeft < oldNodeCount && tail < oldNodeCount) {
            int nextResLeft = -1;
            if (resNode >= 0) {
                int candidate = resLeft[static_cast<std::size_t>(resNode)];
                if (candidate >= 0 && candidate < resNodeCount) {
                    nextResLeft = candidate;
                }
            }
            oldQueue[tail] = nextOldLeft;
            resQueue[tail] = nextResLeft;
            ++tail;
        }

        int nextOldRight = oldRight[oldNode];
        if (nextOldRight >= 0 && nextOldRight < oldNodeCount && tail < oldNodeCount) {
            int nextResRight = -1;
            if (resNode >= 0) {
                int candidate = resRight[static_cast<std::size_t>(resNode)];
                if (candidate >= 0 && candidate < resNodeCount) {
                    nextResRight = candidate;
                }
            }
            oldQueue[tail] = nextOldRight;
            resQueue[tail] = nextResRight;
            ++tail;
        }
    }

    int digitCount[DIGIT_BASE];
    int forbiddenCount[DIGIT_BASE];
    std::memset(digitCount, 0, sizeof(digitCount));
    std::memset(forbiddenCount, 0, sizeof(forbiddenCount));
    for (int pos = 0; pos < tail; ++pos) {
        ++digitCount[oldDigits[pos]];
        if (forbiddenDigits[pos] >= 0) {
            ++forbiddenCount[forbiddenDigits[pos]];
        }
    }

    if (!canComplete(digitCount, forbiddenCount, tail)) {
        writer.writeMinusOne();
        return;
    }

    int maxMatchLength = 0;
    while (maxMatchLength < tail && oldDigits[maxMatchLength] != forbiddenDigits[maxMatchLength]) {
        ++maxMatchLength;
    }
    if (maxMatchLength == tail) {
        BigNumber zero;
        zero.highPart = 0UL;
        zero.lowPart = 0UL;
        writer.writeBigNumber(zero);
        return;
    }

    BigNumber oldNumber = digitsToBigNumber(oldDigits, tail);
    int higherDigits[MAX_OLD_NODES];
    int lowerDigits[MAX_OLD_NODES];
    bool hasHigher = buildClosestCandidate(
        oldDigits, forbiddenDigits, digitCount, forbiddenCount,
        tail, maxMatchLength, true, higherDigits);
    bool hasLower = buildClosestCandidate(
        oldDigits, forbiddenDigits, digitCount, forbiddenCount,
        tail, maxMatchLength, false, lowerDigits);

    BigNumber bestDiff;
    bestDiff.highPart = 0UL;
    bestDiff.lowPart = 0UL;
    bool hasAnswer = false;

    if (hasHigher) {
        bestDiff = absDifference(digitsToBigNumber(higherDigits, tail), oldNumber);
        hasAnswer = true;
    }
    if (hasLower) {
        BigNumber lowerDiff = absDifference(oldNumber, digitsToBigNumber(lowerDigits, tail));
        if (!hasAnswer || isSmaller(lowerDiff, bestDiff)) {
            bestDiff = lowerDiff;
        }
    }
    writer.writeBigNumber(bestDiff);
}

}

int main() {
    FastScanner scanner;
    FastWriter writer;
    int testCount = 0;
    if (!scanner.nextInt(testCount)) {
        return 0;
    }
    for (int caseIdx = 0; caseIdx < testCount; ++caseIdx) {
        solveCase(scanner, writer);
    }
    return 0;
}
