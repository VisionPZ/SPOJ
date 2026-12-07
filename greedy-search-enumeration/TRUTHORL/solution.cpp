#pragma GCC optimize("O3")
#include <cstdio>
#include <cstdlib>
#include <cstring>

static const int maximumQuestionCount = 200;

static char *inputCursor = nullptr;
static char *inputEnd = nullptr;

static int readInteger() {
    while (inputCursor < inputEnd && (*inputCursor < '0' || *inputCursor > '9') && *inputCursor != '-') {
        ++inputCursor;
    }
    bool negativeSign = false;
    if (inputCursor < inputEnd && *inputCursor == '-') {
        negativeSign = true;
        ++inputCursor;
    }
    int value = 0;
    while (inputCursor < inputEnd && *inputCursor >= '0' && *inputCursor <= '9') {
        value = value * 10 + (*inputCursor - '0');
        ++inputCursor;
    }
    return negativeSign ? -value : value;
}

static int parentOf[maximumQuestionCount + 2];
static int parityToParent[maximumQuestionCount + 2];
static int componentSize[maximumQuestionCount + 2];

static int findRoot(int node) {
    if (parentOf[node] != node) {
        int oldParent = parentOf[node];
        int root = findRoot(oldParent);
        parityToParent[node] ^= parityToParent[oldParent];
        parentOf[node] = root;
    }
    return parentOf[node];
}

static char powerTexts[maximumQuestionCount + 1][70];
static int powerLengths[maximumQuestionCount + 1];

static void buildPowerTexts() {
    powerTexts[0][0] = '1';
    powerTexts[0][1] = '\0';
    powerLengths[0] = 1;
    for (int exponent = 1; exponent <= maximumQuestionCount; ++exponent) {
        char *previousText = powerTexts[exponent - 1];
        char *currentText = powerTexts[exponent];
        int currentLength = powerLengths[exponent - 1];
        int carry = 0;
        for (int digitIndex = currentLength - 1; digitIndex >= 0; --digitIndex) {
            int doubledDigit = 2 * (previousText[digitIndex] - '0') + carry;
            currentText[digitIndex] = char('0' + doubledDigit % 10);
            carry = doubledDigit / 10;
        }
        currentText[currentLength] = '\0';
        if (carry > 0) {
            memmove(currentText + 1, currentText, currentLength + 1);
            currentText[0] = char('0' + carry);
            ++currentLength;
        }
        powerLengths[exponent] = currentLength;
    }
}

static char outputBlock[1 << 17];
static int outputLength = 0;

static void writeBytes(const char *text, int length) {
    if (outputLength + length > (1 << 17)) {
        fwrite(outputBlock, 1, outputLength, stdout);
        outputLength = 0;
    }
    memcpy(outputBlock + outputLength, text, length);
    outputLength += length;
}

static char *loadInput() {
    size_t capacity = 1 << 20;
    size_t length = 0;
    char *data = static_cast<char *>(malloc(capacity));
    while (true) {
        if (length == capacity) {
            capacity *= 2;
            data = static_cast<char *>(realloc(data, capacity));
        }
        size_t received = fread(data + length, 1, capacity - length, stdin);
        if (received == 0) {
            break;
        }
        length += received;
    }
    inputCursor = data;
    inputEnd = data + length;
    return data;
}

int main() {
    char *inputData = loadInput();
    (void)inputData;
    buildPowerTexts();
    int caseCount = readInteger();
    for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
        int personCount = readInteger();
        int questionCount = readInteger();
        for (int questionIndex = 0; questionIndex < questionCount; ++questionIndex) {
            parentOf[questionIndex] = questionIndex;
            parityToParent[questionIndex] = 0;
            componentSize[questionIndex] = 1;
        }
        bool consistent = true;
        for (int personIndex = 0; personIndex < personCount; ++personIndex) {
            int firstQuestion = readInteger() - 1;
            int firstAnswer = readInteger();
            int secondQuestion = readInteger() - 1;
            int secondAnswer = readInteger();
            if (!consistent) {
                continue;
            }
            int requiredParity = 1 ^ firstAnswer ^ secondAnswer;
            int firstRoot = findRoot(firstQuestion);
            int firstParity = parityToParent[firstQuestion];
            int secondRoot = findRoot(secondQuestion);
            int secondParity = parityToParent[secondQuestion];
            if (firstRoot == secondRoot) {
                if ((firstParity ^ secondParity) != requiredParity) {
                    consistent = false;
                }
            } else {
                int rootParity = firstParity ^ secondParity ^ requiredParity;
                if (componentSize[firstRoot] < componentSize[secondRoot]) {
                    parentOf[firstRoot] = secondRoot;
                    parityToParent[firstRoot] = rootParity;
                    componentSize[secondRoot] += componentSize[firstRoot];
                } else {
                    parentOf[secondRoot] = firstRoot;
                    parityToParent[secondRoot] = rootParity;
                    componentSize[firstRoot] += componentSize[secondRoot];
                }
            }
        }
        if (!consistent) {
            writeBytes("No Inference\n", 13);
            continue;
        }
        int componentCount = 0;
        for (int questionIndex = 0; questionIndex < questionCount; ++questionIndex) {
            if (parentOf[questionIndex] == questionIndex) {
                ++componentCount;
            }
        }
        if (componentCount == questionCount) {
            writeBytes("No Inference\n", 13);
        } else {
            writeBytes(powerTexts[componentCount], powerLengths[componentCount]);
            writeBytes("\n", 1);
        }
    }
    fwrite(outputBlock, 1, outputLength, stdout);
    return 0;
}
