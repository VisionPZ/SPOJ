#include <cstdint>
#include <cstdio>

static char inputBuffer[1 << 16];
static int inputLength = 0;
static int inputPosition = 0;

static int ReadChar() {
  if (inputPosition == inputLength) {
    inputLength = static_cast<int>(std::fread(inputBuffer, 1, sizeof(inputBuffer), stdin));
    inputPosition = 0;
    if (inputLength == 0) return -1;
  }
  return inputBuffer[inputPosition++];
}

static bool ReadInt(std::int64_t& value) {
  int character = ReadChar();
  while (character == ' ' || character == '\n' || character == '\r' ||
         character == '\t') {
    character = ReadChar();
  }
  if (character == -1) return false;
  std::int64_t result = 0;
  while (character >= '0' && character <= '9') {
    result = result * 10 + (character - '0');
    character = ReadChar();
  }
  value = result;
  return true;
}

int main() {
  std::int64_t testCount = 0;
  if (!ReadInt(testCount)) return 0;
  for (std::int64_t caseIndex = 1; caseIndex <= testCount; caseIndex++) {
    std::int64_t eventCount = 0;
    std::int64_t flightCost = 0;
    std::int64_t daySalary = 0;
    if (!ReadInt(eventCount) || !ReadInt(flightCost) || !ReadInt(daySalary)) {
      return 0;
    }
    std::int64_t previousDate = 0;
    if (!ReadInt(previousDate)) return 0;
    std::int64_t totalCost = flightCost + daySalary;
    const std::int64_t roundTrip = 2 * flightCost + daySalary;
    for (std::int64_t index = 1; index < eventCount; index++) {
      std::int64_t currentDate = 0;
      if (!ReadInt(currentDate)) return 0;
      const std::int64_t stayCost = daySalary * (currentDate - previousDate);
      totalCost += stayCost < roundTrip ? stayCost : roundTrip;
      previousDate = currentDate;
    }
    totalCost += flightCost;
    std::printf("Case #%lld: %lld\n", static_cast<long long>(caseIndex),
                static_cast<long long>(totalCost));
  }
  return 0;
}
