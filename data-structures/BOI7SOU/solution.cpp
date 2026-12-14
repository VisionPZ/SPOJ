#include <charconv>
#include <cstdio>
#include <deque>
#include <string>

struct Sample {
    int index;
    int value;
};

int main() {
    std::string inputData;
    char inputChunk[1 << 16];
    for (;;) {
        std::size_t readBytes = std::fread(inputChunk, 1, sizeof(inputChunk), stdin);
        inputData.append(inputChunk, readBytes);
        if (readBytes < sizeof(inputChunk)) {
            break;
        }
    }
    std::size_t scanPosition = 0;
    auto nextInt = [&](int &result) -> bool {
        while (scanPosition < inputData.size() &&
               (inputData[scanPosition] < '0' || inputData[scanPosition] > '9')) {
            ++scanPosition;
        }
        if (scanPosition >= inputData.size()) {
            return false;
        }
        long long value = 0;
        while (scanPosition < inputData.size() &&
               inputData[scanPosition] >= '0' && inputData[scanPosition] <= '9') {
            value = value * 10 + (inputData[scanPosition] - '0');
            ++scanPosition;
        }
        result = static_cast<int>(value);
        return true;
    };
    int sampleCount = 0;
    int windowLength = 0;
    int noiseLimit = 0;
    if (!nextInt(sampleCount) || !nextInt(windowLength) || !nextInt(noiseLimit)) {
        return 1;
    }
    std::deque<Sample> minimumWindow;
    std::deque<Sample> maximumWindow;
    std::string outputBuffer;
    outputBuffer.reserve(1 << 20);
    bool foundSilence = false;
    for (int position = 0; position < sampleCount; ++position) {
        int value = 0;
        if (!nextInt(value)) {
            return 1;
        }
        while (!minimumWindow.empty() && minimumWindow.back().value >= value) {
            minimumWindow.pop_back();
        }
        minimumWindow.push_back({position, value});
        while (!maximumWindow.empty() && maximumWindow.back().value <= value) {
            maximumWindow.pop_back();
        }
        maximumWindow.push_back({position, value});
        int windowStart = position - windowLength + 1;
        if (windowStart < 0) {
            continue;
        }
        while (minimumWindow.front().index < windowStart) {
            minimumWindow.pop_front();
        }
        while (maximumWindow.front().index < windowStart) {
            maximumWindow.pop_front();
        }
        if (maximumWindow.front().value - minimumWindow.front().value <= noiseLimit) {
            foundSilence = true;
            char digits[16];
            std::to_chars_result converted =
                std::to_chars(digits, digits + sizeof(digits), windowStart + 1);
            outputBuffer.append(digits, converted.ptr);
            outputBuffer.push_back('\n');
            if (outputBuffer.size() >= (1u << 20)) {
                std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
                outputBuffer.clear();
            }
        }
    }
    if (!foundSilence) {
        std::fputs("NONE\n", stdout);
        return 0;
    }
    if (!outputBuffer.empty()) {
        std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    }
    return 0;
}
