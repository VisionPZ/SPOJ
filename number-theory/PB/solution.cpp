#include <cstdio>
#include <string>

const int moduloValue = 10007;
const int exponentModulus = moduloValue - 1;
const size_t flushBlockBytes = 1u << 17;

std::string inputData;
size_t scanPos = 0;
std::string outputBuffer;

void readInput() {
    char chunk[1 << 16];
    size_t got = 0;
    while ((got = fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
        inputData.append(chunk, got);
    }
}

int nextInt() {
    while (scanPos < inputData.size() && (inputData[scanPos] < '0' || inputData[scanPos] > '9')) {
        ++scanPos;
    }
    int value = 0;
    while (scanPos < inputData.size() && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
        value = value * 10 + (inputData[scanPos] - '0');
        ++scanPos;
    }
    return value;
}

void appendOutput(int answer) {
    outputBuffer += std::to_string(answer);
    outputBuffer += '\n';
    if (outputBuffer.size() >= flushBlockBytes) {
        fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
        outputBuffer.clear();
    }
}

int modPow(int baseValue, int exponentValue, int modulusValue) {
    int resultValue = 1;
    int reducedBase = baseValue % modulusValue;
    int remaining = exponentValue;
    while (remaining > 0) {
        if (remaining & 1) {
            resultValue = resultValue * reducedBase % modulusValue;
        }
        reducedBase = reducedBase * reducedBase % modulusValue;
        remaining >>= 1;
    }
    return resultValue;
}

int solveCase() {
    int nValue = nextInt();
    int baseValue = nValue + 1;
    int reducedBase = baseValue % moduloValue;
    if (reducedBase == 0) {
        return 0;
    }
    int reducedExponent = (nValue - 1) % exponentModulus;
    return modPow(reducedBase, reducedExponent, moduloValue);
}

int main() {
    readInput();
    int caseCount = nextInt();
    for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
        appendOutput(solveCase());
    }
    fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    return 0;
}
