#include <cstdio>
#include <cstdint>
#include <string>
#include <vector>

static std::vector<char> inputData;
static size_t scanPos = 0;

static long long nextInteger() {
  while (scanPos < inputData.size() &&
         (inputData[scanPos] < '0' || inputData[scanPos] > '9')) {
    scanPos++;
  }
  long long value = 0;
  while (scanPos < inputData.size() &&
         inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
    value = value * 10 + (inputData[scanPos] - '0');
    scanPos++;
  }
  return value;
}

static long long monthDays(long long year, long long month, long long yearLength,
                           long long moonPeriod, long long dayLength) {
  const long long daysPerYear = yearLength / dayLength;
  const long long startDay = (year - 1) * daysPerYear;
  const long long endDay = year * daysPerYear;
  const long long firstMoonIndex =
      (startDay * dayLength + moonPeriod - 1) / moonPeriod;
  const long long startMoonDay = firstMoonIndex * moonPeriod / dayLength;
  if (month == 0) {
    return startMoonDay < endDay ? startMoonDay - startDay : endDay - startDay;
  }
  const long long beginDay =
      (firstMoonIndex + month - 1) * moonPeriod / dayLength;
  if (beginDay >= endDay) {
    return 0;
  }
  const long long nextDay = (firstMoonIndex + month) * moonPeriod / dayLength;
  return nextDay < endDay ? nextDay - beginDay : endDay - beginDay;
}

int main() {
  char chunk[1 << 16];
  size_t got;
  while ((got = fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    inputData.insert(inputData.end(), chunk, chunk + got);
  }

  const int testCount = static_cast<int>(nextInteger());
  std::string outputBuffer;
  outputBuffer.reserve(1 << 16);
  for (int test = 0; test < testCount; test++) {
    const long long yearLength = nextInteger();
    const long long moonPeriod = nextInteger();
    const long long dayLength = nextInteger();
    const int queryCount = static_cast<int>(nextInteger());
    for (int query = 0; query < queryCount; query++) {
      const long long year = nextInteger();
      const long long month = nextInteger();
      const long long answer =
          monthDays(year, month, yearLength, moonPeriod, dayLength);
      outputBuffer += std::to_string(answer);
      outputBuffer += '\n';
      if (outputBuffer.size() >= (1u << 16)) {
        fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
        outputBuffer.clear();
      }
    }
  }
  fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  return 0;
}
