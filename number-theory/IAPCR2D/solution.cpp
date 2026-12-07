#pragma GCC optimize("O3")
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <sys/stat.h>

constexpr int kFactorialLimit = 10000;
constexpr int kTableLimit = 160;
constexpr int kFlushBytes = 131072;
constexpr int kQueryLimit = 100000;

int smallestFactor[kFactorialLimit + 1];
int primeExponent[kFactorialLimit + 1];
unsigned __int128 tableCounts[kTableLimit];
int tableNumbers[kTableLimit];
char outputBuffer[kFlushBytes + 64];

char* readAllInput(size_t& length) {
  size_t capacity = 1 << 16;
  struct stat info;
  if (fstat(0, &info) == 0 && info.st_size > 0) {
    capacity = static_cast<size_t>(info.st_size) + 1;
  }
  char* data = new char[capacity];
  size_t used = 0;
  for (;;) {
    if (used == capacity) {
      capacity *= 2;
      char* grown = new char[capacity];
      std::memcpy(grown, data, used);
      delete[] data;
      data = grown;
    }
    size_t got = std::fread(data + used, 1, capacity - used, stdin);
    used += got;
    if (got == 0) {
      break;
    }
  }
  length = used;
  return data;
}

int main() {
  size_t inputLength = 0;
  char* inputText = readAllInput(inputLength);
  const char* text = inputText;
  size_t position = 0;

  auto nextValue = [&](uint64_t& value) -> bool {
    while (position < inputLength && (text[position] < '0' || text[position] > '9')) {
      ++position;
    }
    if (position >= inputLength) {
      return false;
    }
    value = 0;
    while (position < inputLength && text[position] >= '0' && text[position] <= '9') {
      unsigned digit = static_cast<unsigned>(text[position] - '0');
      if (value > (UINT64_MAX - digit) / 10) {
        value = UINT64_MAX;
        while (position < inputLength && text[position] >= '0' && text[position] <= '9') {
          ++position;
        }
        return true;
      }
      value = value * 10 + digit;
      ++position;
    }
    return true;
  };

  uint64_t declaredCases = 0;
  if (!nextValue(declaredCases)) {
    return 0;
  }

  size_t queryStart = position;
  size_t caseCount = 0;
  uint64_t largestQuery = 0;
  while (caseCount < static_cast<size_t>(kQueryLimit) && caseCount < declaredCases) {
    uint64_t value = 0;
    if (!nextValue(value)) {
      break;
    }
    if (value != UINT64_MAX && value > largestQuery) {
      largestQuery = value;
    }
    ++caseCount;
  }

  for (int candidate = 2; candidate <= kFactorialLimit; ++candidate) {
    if (smallestFactor[candidate] != 0) {
      continue;
    }
    for (int multiple = candidate; multiple <= kFactorialLimit; multiple += candidate) {
      if (smallestFactor[multiple] == 0) {
        smallestFactor[multiple] = candidate;
      }
    }
  }

  unsigned __int128 divisorCount = 1;
  int tableSize = 0;
  for (int factorialIndex = 1; factorialIndex <= kFactorialLimit; ++factorialIndex) {
    int remaining = factorialIndex;
    while (remaining > 1) {
      int prime = smallestFactor[remaining];
      int added = 0;
      while (remaining % prime == 0) {
        ++added;
        remaining /= prime;
      }
      int oldExponent = primeExponent[prime];
      int newExponent = oldExponent + added;
      divisorCount /= static_cast<unsigned>(oldExponent + 1);
      divisorCount *= static_cast<unsigned>(newExponent + 1);
      primeExponent[prime] = newExponent;
    }
    if (divisorCount > static_cast<unsigned __int128>(largestQuery)) {
      break;
    }
    tableCounts[tableSize] = divisorCount;
    tableNumbers[tableSize] = factorialIndex;
    ++tableSize;
  }

  size_t outputUsed = 0;
  position = queryStart;
  for (size_t caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    uint64_t queryValue = 0;
    nextValue(queryValue);
    int answer = 0;
    unsigned __int128 queried = static_cast<unsigned __int128>(queryValue);
    int low = 0;
    int high = tableSize - 1;
    if (tableSize > 0 && queried >= tableCounts[0] && queried <= tableCounts[tableSize - 1]) {
      while (low <= high) {
        int middle = (low + high) / 2;
        if (tableCounts[middle] == queried) {
          answer = tableNumbers[middle];
          break;
        }
        if (tableCounts[middle] < queried) {
          low = middle + 1;
        } else {
          high = middle - 1;
        }
      }
    }
    if (answer > 0) {
      char digits[8];
      int digitCount = 0;
      int scaled = answer;
      while (scaled > 0) {
        digits[digitCount] = static_cast<char>('0' + scaled % 10);
        ++digitCount;
        scaled /= 10;
      }
      while (digitCount > 0) {
        --digitCount;
        outputBuffer[outputUsed] = digits[digitCount];
        ++outputUsed;
      }
    } else {
      outputBuffer[outputUsed] = 'n';
      outputBuffer[outputUsed + 1] = 'a';
      outputBuffer[outputUsed + 2] = 'i';
      outputUsed += 3;
    }
    outputBuffer[outputUsed] = '\n';
    ++outputUsed;
    if (outputUsed >= kFlushBytes) {
      std::fwrite(outputBuffer, 1, outputUsed, stdout);
      outputUsed = 0;
    }
  }
  if (outputUsed > 0) {
    std::fwrite(outputBuffer, 1, outputUsed, stdout);
  }
  return 0;
}
