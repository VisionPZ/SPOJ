#include <cstdio>
#include <string>
#include <vector>

static const int flushThresholdBytes = 1 << 17;

static std::string readAllInput() {
  std::string inputText;
  char chunk[1 << 16];
  size_t received;
  while ((received = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    inputText.append(chunk, received);
  }
  return inputText;
}

static bool readNextInteger(const char *inputText, size_t inputLength,
                            size_t &scanPosition, long long &value) {
  while (scanPosition < inputLength) {
    char current = inputText[scanPosition];
    if (current >= '0' && current <= '9') {
      break;
    }
    if (current == '-' && scanPosition + 1 < inputLength &&
        inputText[scanPosition + 1] >= '0' &&
        inputText[scanPosition + 1] <= '9') {
      break;
    }
    scanPosition++;
  }
  if (scanPosition >= inputLength) {
    return false;
  }
  bool negative = false;
  if (inputText[scanPosition] == '-') {
    negative = true;
    scanPosition++;
  }
  unsigned long long magnitude = 0;
  while (scanPosition < inputLength && inputText[scanPosition] >= '0' &&
         inputText[scanPosition] <= '9') {
    magnitude = magnitude * 10ULL +
                static_cast<unsigned long long>(inputText[scanPosition] - '0');
    scanPosition++;
  }
  value = negative ? static_cast<long long>(0ULL - magnitude)
                   : static_cast<long long>(magnitude);
  return true;
}

static unsigned long long absoluteGap(long long firstValue,
                                      long long secondValue) {
  if (firstValue >= secondValue) {
    return static_cast<unsigned long long>(firstValue) -
           static_cast<unsigned long long>(secondValue);
  }
  return static_cast<unsigned long long>(secondValue) -
         static_cast<unsigned long long>(firstValue);
}

int main() {
  std::string inputText = readAllInput();
  const char *inputData = inputText.data();
  size_t inputLength = inputText.size();
  size_t scanPosition = 0;

  std::string outputText;
  outputText.reserve(flushThresholdBytes + 32);
  std::vector<long long> sequenceValues;
  std::vector<int> gapStamp;
  int currentStamp = 0;

  long long headerValue = 0;
  while (readNextInteger(inputData, inputLength, scanPosition, headerValue)) {
    if (headerValue <= 0) {
      break;
    }
    int caseLength = static_cast<int>(headerValue);
    if (static_cast<int>(sequenceValues.size()) < caseLength) {
      sequenceValues.resize(caseLength);
    }
    bool complete = true;
    for (int valueIndex = 0; valueIndex < caseLength; valueIndex++) {
      if (!readNextInteger(inputData, inputLength, scanPosition,
                           sequenceValues[valueIndex])) {
        complete = false;
        break;
      }
    }
    if (!complete) {
      break;
    }
    bool jolly = true;
    if (caseLength > 1) {
      if (static_cast<int>(gapStamp.size()) < caseLength) {
        gapStamp.resize(caseLength, 0);
      }
      currentStamp++;
      for (int pairIndex = 0; pairIndex + 1 < caseLength; pairIndex++) {
        unsigned long long gap = absoluteGap(sequenceValues[pairIndex],
                                             sequenceValues[pairIndex + 1]);
        if (gap == 0 || gap >= static_cast<unsigned long long>(caseLength) ||
            gapStamp[static_cast<size_t>(gap)] == currentStamp) {
          jolly = false;
          break;
        }
        gapStamp[static_cast<size_t>(gap)] = currentStamp;
      }
    }
    outputText.append(jolly ? "Jolly\n" : "Not jolly\n");
    if (static_cast<int>(outputText.size()) >= flushThresholdBytes) {
      std::fwrite(outputText.data(), 1, outputText.size(), stdout);
      outputText.clear();
    }
  }
  if (!outputText.empty()) {
    std::fwrite(outputText.data(), 1, outputText.size(), stdout);
  }
  return 0;
}
