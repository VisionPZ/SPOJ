#include <algorithm>
#include <cstdio>
#include <vector>

const size_t readBlockBytes = 1 << 18;
const size_t flushBlockBytes = 1 << 18;
const char hexDigits[] = "0123456789ABCDEF";

struct NameSpan {
    size_t offset;
    size_t length;
};

struct NameComparator {
    const char* buffer;

    explicit NameComparator(const char* dataBuffer) : buffer(dataBuffer) {}

    bool operator()(const NameSpan& left, const NameSpan& right) const {
        const unsigned char* leftBytes = reinterpret_cast<const unsigned char*>(buffer + left.offset);
        const unsigned char* rightBytes = reinterpret_cast<const unsigned char*>(buffer + right.offset);
        size_t sharedLength = left.length < right.length ? left.length : right.length;
        for (size_t idx = 0; idx < sharedLength; ++idx) {
            unsigned int leftCode = leftBytes[idx];
            unsigned int rightCode = rightBytes[idx];
            if (leftCode >= 65U && leftCode <= 90U) {
                leftCode += 32U;
            }
            if (rightCode >= 65U && rightCode <= 90U) {
                rightCode += 32U;
            }
            if (leftCode != rightCode) {
                return leftCode < rightCode;
            }
        }
        if (left.length != right.length) {
            return left.length < right.length;
        }
        for (size_t idx = 0; idx < left.length; ++idx) {
            if (leftBytes[idx] != rightBytes[idx]) {
                return leftBytes[idx] < rightBytes[idx];
            }
        }
        return false;
    }
};

static char readBuffer[readBlockBytes];
static char outputBuffer[flushBlockBytes];

int main() {
    std::vector<char> inputData;
    while (true) {
        size_t bytesRead = std::fread(readBuffer, 1, readBlockBytes, stdin);
        if (bytesRead == 0) {
            break;
        }
        inputData.insert(inputData.end(), readBuffer, readBuffer + bytesRead);
    }

    size_t dataSize = inputData.size();
    size_t scanPos = 0;
    if (dataSize >= 3 &&
        static_cast<unsigned char>(inputData[0]) == 0xEFU &&
        static_cast<unsigned char>(inputData[1]) == 0xBBU &&
        static_cast<unsigned char>(inputData[2]) == 0xBFU) {
        scanPos = 3;
    }

    bool hasKey = false;
    unsigned int encryptionKey = 0;
    std::vector<NameSpan> nameList;

    while (scanPos < dataSize) {
        while (scanPos < dataSize && (inputData[scanPos] == '\n' || inputData[scanPos] == '\r')) {
            ++scanPos;
        }
        if (scanPos >= dataSize) {
            break;
        }
        size_t lineStart = scanPos;
        while (scanPos < dataSize && inputData[scanPos] != '\n' && inputData[scanPos] != '\r') {
            ++scanPos;
        }
        size_t lineEnd = scanPos;

        size_t firstByte = lineStart;
        while (firstByte < lineEnd && static_cast<unsigned char>(inputData[firstByte]) <= 32U) {
            ++firstByte;
        }
        size_t lastByte = lineEnd;
        while (lastByte > firstByte && static_cast<unsigned char>(inputData[lastByte - 1]) <= 32U) {
            --lastByte;
        }
        if (firstByte >= lastByte) {
            continue;
        }

        if (!hasKey) {
            bool isNegative = false;
            size_t digitPos = firstByte;
            if (inputData[digitPos] == '-' || inputData[digitPos] == '+') {
                isNegative = (inputData[digitPos] == '-');
                ++digitPos;
            }
            if (digitPos >= lastByte) {
                return 0;
            }
            unsigned int keyValue = 0;
            for (size_t pos = digitPos; pos < lastByte; ++pos) {
                unsigned char currentByte = static_cast<unsigned char>(inputData[pos]);
                if (currentByte < '0' || currentByte > '9') {
                    return 0;
                }
                if (keyValue <= 10U) {
                    keyValue = keyValue * 10U + static_cast<unsigned int>(currentByte - '0');
                }
            }
            if ((isNegative && keyValue > 0U) || keyValue > 3U) {
                return 0;
            }
            encryptionKey = keyValue;
            hasKey = true;
        } else {
            if (lastByte - firstByte == 1 && inputData[firstByte] == '*') {
                break;
            }
            NameSpan span;
            span.offset = firstByte;
            span.length = lastByte - firstByte;
            nameList.push_back(span);
        }
    }

    if (!nameList.empty()) {
        std::sort(nameList.begin(), nameList.end(), NameComparator(&inputData[0]));
    }

    size_t outputLength = 0;
    size_t nameCount = nameList.size();
    for (size_t nameIdx = 0; nameIdx < nameCount; ++nameIdx) {
        const unsigned char* nameBytes =
            reinterpret_cast<const unsigned char*>(&inputData[0] + nameList[nameIdx].offset);
        size_t nameLength = nameList[nameIdx].length;
        for (size_t charIdx = 0; charIdx < nameLength; ++charIdx) {
            if (outputLength + 2 >= flushBlockBytes) {
                std::fwrite(outputBuffer, 1, outputLength, stdout);
                outputLength = 0;
            }
            unsigned int codeValue = static_cast<unsigned int>(nameBytes[charIdx]) + encryptionKey;
            outputBuffer[outputLength++] = hexDigits[(codeValue >> 4) & 15U];
            outputBuffer[outputLength++] = hexDigits[codeValue & 15U];
        }
        if (outputLength + 1 >= flushBlockBytes) {
            std::fwrite(outputBuffer, 1, outputLength, stdout);
            outputLength = 0;
        }
        outputBuffer[outputLength++] = '\n';
    }

    if (outputLength > 0) {
        std::fwrite(outputBuffer, 1, outputLength, stdout);
    }
    return 0;
}
