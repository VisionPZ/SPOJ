#include <cstdio>
#include <cstring>

namespace {

const int kMaxLen = 60;
const int kWords = 4;
const unsigned long long kPrintBase = 1000000000ULL;

struct Number {
  unsigned long long word[kWords];
};

void addTo(Number &target, const Number &source) {
  unsigned __int128 carry = 0;
  for (int index = 0; index < kWords; index++) {
    unsigned __int128 sum =
        static_cast<unsigned __int128>(target.word[index]) + source.word[index] + carry;
    target.word[index] = static_cast<unsigned long long>(sum);
    carry = sum >> 64;
  }
}

bool isZero(const Number &value) {
  for (int index = 0; index < kWords; index++) {
    if (value.word[index] != 0) return false;
  }
  return true;
}

void printNumber(const Number &value) {
  if (isZero(value)) {
    std::printf("0\n");
    return;
  }
  unsigned long long digits[kWords];
  for (int index = 0; index < kWords; index++) digits[index] = value.word[index];
  int top = kWords - 1;
  while (digits[top] == 0) top--;
  unsigned chunks[kWords * 3];
  int chunkCount = 0;
  while (top >= 0) {
    unsigned __int128 remainder = 0;
    for (int index = top; index >= 0; index--) {
      unsigned __int128 current = (remainder << 64) | digits[index];
      digits[index] = static_cast<unsigned long long>(current / kPrintBase);
      remainder = current % kPrintBase;
    }
    chunks[chunkCount++] = static_cast<unsigned>(remainder);
    while (top >= 0 && digits[top] == 0) top--;
  }
  std::printf("%u", chunks[chunkCount - 1]);
  for (int index = chunkCount - 2; index >= 0; index--) {
    std::printf("%09u", chunks[index]);
  }
  std::printf("\n");
}

Number current[kMaxLen + 1][kMaxLen + 1];
Number following[kMaxLen + 1][kMaxLen + 1];
Number running[kMaxLen + 1];
char first[kMaxLen + 1];
char second[kMaxLen + 1];
char wanted[kMaxLen + 1];

}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 0; caseIndex < caseCount; caseIndex++) {
    if (std::scanf("%60s", first) != 1) return 0;
    if (std::scanf("%60s", second) != 1) return 0;
    if (std::scanf("%60s", wanted) != 1) return 0;
    const int firstLen = static_cast<int>(std::strlen(first));
    const int secondLen = static_cast<int>(std::strlen(second));
    const int wantedLen = static_cast<int>(std::strlen(wanted));
    if (wantedLen > firstLen + secondLen) {
      std::printf("0\n");
      continue;
    }
    for (int row = 0; row <= firstLen; row++) {
      std::memset(current[row], 0, sizeof(Number) * (secondLen + 1));
    }
    current[0][0].word[0] = 1;
    for (int step = 0; step < wantedLen; step++) {
      for (int row = 0; row <= firstLen; row++) {
        std::memset(following[row], 0, sizeof(Number) * (secondLen + 1));
      }
      const char target = wanted[step];
      std::memset(running, 0, sizeof(Number) * (secondLen + 1));
      for (int row = 0; row <= firstLen; row++) {
        for (int column = 0; column <= secondLen; column++) {
          addTo(running[column], current[row][column]);
        }
        if (row < firstLen && first[row] == target) {
          for (int column = 0; column <= secondLen; column++) {
            addTo(following[row + 1][column], running[column]);
          }
        }
      }
      std::memset(running, 0, sizeof(Number) * (firstLen + 1));
      for (int column = 0; column <= secondLen; column++) {
        for (int row = 0; row <= firstLen; row++) {
          addTo(running[row], current[row][column]);
        }
        if (column < secondLen && second[column] == target) {
          for (int row = 0; row <= firstLen; row++) {
            addTo(following[row][column + 1], running[row]);
          }
        }
      }
      for (int row = 0; row <= firstLen; row++) {
        std::memcpy(current[row], following[row], sizeof(Number) * (secondLen + 1));
      }
    }
    Number total;
    std::memset(&total, 0, sizeof total);
    for (int row = 0; row <= firstLen; row++) {
      for (int column = 0; column <= secondLen; column++) {
        addTo(total, current[row][column]);
      }
    }
    printNumber(total);
  }
  return 0;
}
