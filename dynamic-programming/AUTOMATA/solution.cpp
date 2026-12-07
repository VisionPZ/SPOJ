#include <cstdio>
#include <cstdint>
#include <string>
#include <utility>
#include <vector>

namespace {

constexpr size_t readBlockBytes = 1u << 20;

bool wildcardMatch(const char *pattern, size_t patternLength,
                   const char *subject, size_t subjectLength,
                   std::vector<uint64_t> &letterMasks,
                   std::vector<uint64_t> &currentRow,
                   std::vector<uint64_t> &followingRow) {
  size_t wordCount = subjectLength / 64 + 1;
  letterMasks.assign(26 * wordCount, 0);
  for (size_t textPos = 0; textPos < subjectLength; ++textPos) {
    unsigned char character = static_cast<unsigned char>(subject[textPos]);
    if (character >= 'a' && character <= 'z') {
      size_t slot = static_cast<size_t>(character - 'a') * wordCount +
                    (textPos + 1) / 64;
      letterMasks[slot] |= uint64_t(1) << ((textPos + 1) & 63);
    }
  }
  currentRow.assign(wordCount, 0);
  followingRow.assign(wordCount, 0);
  uint64_t *currentBits = currentRow.data();
  uint64_t *followingBits = followingRow.data();
  currentBits[0] = 1;
  for (size_t patternPos = 0; patternPos < patternLength; ++patternPos) {
    char token = pattern[patternPos];
    bool anyAlive = false;
    if (token == '*') {
      size_t firstWord = wordCount;
      size_t firstBit = 0;
      for (size_t wordIndex = 0; wordIndex < wordCount; ++wordIndex) {
        if (currentBits[wordIndex] != 0) {
          firstWord = wordIndex;
          uint64_t word = currentBits[wordIndex];
          while ((word & (uint64_t(1) << firstBit)) == 0) {
            ++firstBit;
          }
          break;
        }
      }
      if (firstWord == wordCount) {
        return false;
      }
      for (size_t wordIndex = 0; wordIndex < firstWord; ++wordIndex) {
        followingBits[wordIndex] = 0;
      }
      followingBits[firstWord] = ~uint64_t(0) << firstBit;
      for (size_t wordIndex = firstWord + 1; wordIndex < wordCount;
           ++wordIndex) {
        followingBits[wordIndex] = ~uint64_t(0);
      }
    } else if (token == '?') {
      uint64_t carry = 0;
      for (size_t wordIndex = 0; wordIndex < wordCount; ++wordIndex) {
        uint64_t word = currentBits[wordIndex];
        uint64_t shifted = word | (word << 1) | carry;
        followingBits[wordIndex] = shifted;
        carry = word >> 63;
        if (shifted != 0) {
          anyAlive = true;
        }
      }
      if (!anyAlive) {
        return false;
      }
    } else {
      if (token < 'a' || token > 'z') {
        return false;
      }
      size_t base = static_cast<size_t>(token - 'a') * wordCount;
      uint64_t carry = 0;
      for (size_t wordIndex = 0; wordIndex < wordCount; ++wordIndex) {
        uint64_t word = currentBits[wordIndex];
        uint64_t shifted =
            ((word << 1) | carry) & letterMasks[base + wordIndex];
        followingBits[wordIndex] = shifted;
        carry = word >> 63;
        if (shifted != 0) {
          anyAlive = true;
        }
      }
      if (!anyAlive) {
        return false;
      }
    }
    std::swap(currentBits, followingBits);
  }
  return ((currentBits[subjectLength / 64] >> (subjectLength & 63)) &
          uint64_t(1)) != 0;
}

}

int main() {
  std::vector<char> inputData;
  std::vector<char> readChunk(readBlockBytes);
  for (;;) {
    size_t received = std::fread(readChunk.data(), 1, readBlockBytes, stdin);
    inputData.insert(inputData.end(), readChunk.begin(),
                     readChunk.begin() + received);
    if (received < readBlockBytes) {
      break;
    }
  }
  size_t scanPos = 0;
  while (scanPos < inputData.size() &&
         (inputData[scanPos] < '0' || inputData[scanPos] > '9')) {
    ++scanPos;
  }
  int caseCount = 0;
  while (scanPos < inputData.size() && inputData[scanPos] >= '0' &&
         inputData[scanPos] <= '9') {
    caseCount = caseCount * 10 + (inputData[scanPos] - '0');
    ++scanPos;
  }
  while (scanPos < inputData.size() && inputData[scanPos] != '\n') {
    ++scanPos;
  }
  if (scanPos < inputData.size()) {
    ++scanPos;
  }
  std::string outputText;
  outputText.reserve(static_cast<size_t>(caseCount) * 4);
  std::vector<uint64_t> letterMasks;
  std::vector<uint64_t> currentRow;
  std::vector<uint64_t> followingRow;
  for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    const char *pattern = inputData.data() + scanPos;
    size_t patternLength = 0;
    while (scanPos < inputData.size() && inputData[scanPos] != '\n') {
      ++scanPos;
      ++patternLength;
    }
    if (patternLength > 0 && pattern[patternLength - 1] == '\r') {
      --patternLength;
    }
    if (scanPos < inputData.size()) {
      ++scanPos;
    }
    const char *subject = inputData.data() + scanPos;
    size_t subjectLength = 0;
    while (scanPos < inputData.size() && inputData[scanPos] != '\n') {
      ++scanPos;
      ++subjectLength;
    }
    if (subjectLength > 0 && subject[subjectLength - 1] == '\r') {
      --subjectLength;
    }
    if (scanPos < inputData.size()) {
      ++scanPos;
    }
    if (wildcardMatch(pattern, patternLength, subject, subjectLength,
                      letterMasks, currentRow, followingRow)) {
      outputText += "Yes\n";
    } else {
      outputText += "No\n";
    }
  }
  if (!outputText.empty()) {
    std::fwrite(outputText.data(), 1, outputText.size(), stdout);
  }
  return 0;
}
