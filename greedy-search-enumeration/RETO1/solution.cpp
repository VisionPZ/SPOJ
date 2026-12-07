#include <cstdint>
#include <cstdio>
#include <string>

static const size_t flushBlockBytes = 1u << 17;

static std::string readInputBytes() {
  std::string inputData;
  char chunk[1u << 16];
  size_t got = 0;
  while ((got = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    inputData.append(chunk, got);
  }
  return inputData;
}

static bool nextInt64(const std::string &inputData, size_t &scanPosition,
                      int64_t &parsedValue) {
  while (scanPosition < inputData.size() && inputData[scanPosition] != '-' &&
         (inputData[scanPosition] < '0' || inputData[scanPosition] > '9')) {
    scanPosition++;
  }
  if (scanPosition >= inputData.size()) {
    return false;
  }
  bool negative = false;
  if (inputData[scanPosition] == '-') {
    negative = true;
    scanPosition++;
  }
  int64_t magnitude = 0;
  while (scanPosition < inputData.size() && inputData[scanPosition] >= '0' &&
         inputData[scanPosition] <= '9') {
    magnitude = magnitude * 10 + static_cast<int64_t>(inputData[scanPosition] - '0');
    scanPosition++;
  }
  parsedValue = negative ? -magnitude : magnitude;
  return true;
}

static void flushOutputBuffer(std::string &outputBuffer) {
  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    outputBuffer.clear();
  }
}

int main() {
  std::string inputData = readInputBytes();
  size_t scanPosition = 0;
  std::string outputBuffer;
  outputBuffer.reserve(flushBlockBytes);

  int64_t wordCount = 0;
  int64_t delay = 0;
  while (nextInt64(inputData, scanPosition, wordCount) &&
         nextInt64(inputData, scanPosition, delay)) {
    if (wordCount <= 0) {
      break;
    }
    int64_t previousTime = 0;
    if (!nextInt64(inputData, scanPosition, previousTime)) {
      break;
    }
    int64_t remainingCount = 1;
    for (int64_t seenCount = 1; seenCount < wordCount; seenCount++) {
      int64_t currentTime = 0;
      if (!nextInt64(inputData, scanPosition, currentTime)) {
        break;
      }
      if (currentTime - previousTime > delay) {
        remainingCount = 1;
      } else {
        remainingCount++;
      }
      previousTime = currentTime;
    }
    outputBuffer.append(std::to_string(remainingCount));
    outputBuffer.push_back('\n');
    if (outputBuffer.size() >= flushBlockBytes) {
      flushOutputBuffer(outputBuffer);
    }
  }

  flushOutputBuffer(outputBuffer);
  return 0;
}
