#pragma GCC optimize("O3")
#include <cstdint>
#include <cstdio>

static char inputBuffer[1 << 25];
static size_t inputLength = 0;

static void readAllInput() {
  while (inputLength < sizeof(inputBuffer)) {
    size_t gained = fread(inputBuffer + inputLength, 1,
                          sizeof(inputBuffer) - inputLength, stdin);
    if (gained == 0) {
      break;
    }
    inputLength += gained;
  }
}

struct TokenScanner {
  const char* cursor;
  const char* stop;

  uint32_t nextInteger() {
    while (cursor < stop && (*cursor < '0' || *cursor > '9')) {
      ++cursor;
    }
    uint32_t value = 0;
    while (cursor < stop && *cursor >= '0' && *cursor <= '9') {
      value = value * 10 + static_cast<uint32_t>(*cursor - '0');
      ++cursor;
    }
    return value;
  }
};

static void writeUnsigned(unsigned long long number) {
  char digits[24];
  int length = 0;
  do {
    digits[length] = static_cast<char>('0' + number % 10);
    ++length;
    number /= 10;
  } while (number != 0);
  for (int low = 0, high = length - 1; low < high; ++low, --high) {
    char saved = digits[low];
    digits[low] = digits[high];
    digits[high] = saved;
  }
  digits[length] = '\n';
  ++length;
  fwrite(digits, 1, static_cast<size_t>(length), stdout);
}

int main() {
  readAllInput();
  TokenScanner scanner{inputBuffer, inputBuffer + inputLength};
  uint32_t residentCount = scanner.nextInteger();
  if (residentCount == 1) {
    writeUnsigned(scanner.nextInteger());
    return 0;
  }
  static uint32_t setBitCounts[20];
  for (uint32_t residentIndex = 0; residentIndex < residentCount;
       ++residentIndex) {
    uint32_t nameValue = scanner.nextInteger();
    for (int bit = 0; bit < 20; ++bit) {
      setBitCounts[bit] += (nameValue >> bit) & 1u;
    }
  }
  unsigned long long planetValue = 0;
  for (int bit = 0; bit < 20; ++bit) {
    unsigned long long onesCount = setBitCounts[bit];
    planetValue += onesCount *
                   (static_cast<unsigned long long>(residentCount) - onesCount) *
                   (1ULL << bit);
  }
  writeUnsigned(planetValue);
  return 0;
}
