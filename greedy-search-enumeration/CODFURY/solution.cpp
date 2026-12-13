#include <cstddef>
#include <cstdio>
#include <vector>

namespace {

char buffer[1 << 16];
int bufferPosition = 0;
int bufferLength = 0;

int nextCharacter() {
  if (bufferPosition == bufferLength) {
    bufferLength = static_cast<int>(std::fread(buffer, 1, sizeof(buffer), stdin));
    bufferPosition = 0;
    if (bufferLength == 0) return -1;
  }
  return buffer[bufferPosition++];
}

bool readInteger(long long &value) {
  int character = nextCharacter();
  while (character != -1 && (character < '0' || character > '9')) {
    character = nextCharacter();
  }
  if (character == -1) return false;
  value = 0;
  while (character >= '0' && character <= '9') {
    value = value * 10 + (character - '0');
    character = nextCharacter();
  }
  return true;
}

}

int main() {
  long long caseCount;
  if (!readInteger(caseCount)) return 0;
  while (caseCount-- > 0) {
    long long planetCount;
    long long limit;
    if (!readInteger(planetCount) || !readInteger(limit)) return 0;
    std::vector<long long> prefix(static_cast<std::size_t>(planetCount) + 1, 0);
    for (long long index = 0; index < planetCount; index++) {
      long long autobots;
      if (!readInteger(autobots)) return 0;
      prefix[static_cast<std::size_t>(index) + 1] = prefix[static_cast<std::size_t>(index)] + autobots;
    }
    int bestLength = 0;
    long long bestSum = 0;
    int right = 0;
    for (int left = 0; left < planetCount; left++) {
      if (right < left) right = left;
      while (right < planetCount && prefix[right + 1] - prefix[left] <= limit) right++;
      int length = right - left;
      long long sum = prefix[right] - prefix[left];
      if (length > bestLength || (length == bestLength && length > 0 && sum < bestSum)) {
        bestLength = length;
        bestSum = sum;
      }
    }
    std::printf("%lld %d\n", bestSum, bestLength);
  }
  return 0;
}
