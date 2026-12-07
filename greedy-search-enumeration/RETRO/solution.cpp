#pragma GCC optimize("O3")
#include <cstdio>
#include <cstring>

static const int MAXIMUM_STRAND_LENGTH = 1000;
static const int INPUT_CAPACITY = 1 << 25;
static const int OUTPUT_CAPACITY = 1 << 18;

static char inputBytes[INPUT_CAPACITY];
static unsigned short similarityTable[MAXIMUM_STRAND_LENGTH + 2][MAXIMUM_STRAND_LENGTH + 2];
static char answerDigits[MAXIMUM_STRAND_LENGTH + 1][5];
static signed char answerDigitCount[MAXIMUM_STRAND_LENGTH + 1];
static char outputBytes[OUTPUT_CAPACITY];

int main() {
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
    return 0;
}
