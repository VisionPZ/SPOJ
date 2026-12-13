#include <cstdio>
#include <vector>

namespace {

char inputBuffer[1 << 16];
int inputLength = 0;
int inputPosition = 0;

int readByte() {
  if (inputPosition == inputLength) {
    inputLength =
        static_cast<int>(std::fread(inputBuffer, 1, sizeof(inputBuffer), stdin));
    inputPosition = 0;
    if (inputLength <= 0) return -1;
  }
  return inputBuffer[inputPosition++];
}

bool readInt(int &target) {
  int value = readByte();
  while (value == ' ' || value == '\n' || value == '\r' || value == '\t') {
    value = readByte();
  }
  if (value == -1) return false;
  int sign = 1;
  if (value == '-') {
    sign = -1;
    value = readByte();
  }
  int result = 0;
  while (value >= '0' && value <= '9') {
    result = result * 10 + (value - '0');
    value = readByte();
  }
  target = sign * result;
  return true;
}

}

int main() {
  int cityCount = 0;
  int boxCount = 0;
  while (readInt(cityCount) && readInt(boxCount)) {
    if (cityCount == -1 && boxCount == -1) break;
    std::vector<int> population(cityCount);
    int largest = 0;
    for (int index = 0; index < cityCount; index++) {
      if (!readInt(population[index])) return 1;
      if (population[index] > largest) largest = population[index];
    }
    int low = 1;
    int high = largest;
    while (low < high) {
      int middle = low + (high - low) / 2;
      long long needed = 0;
      for (int index = 0; index < cityCount; index++) {
        needed += (population[index] + middle - 1) / middle;
        if (needed > boxCount) break;
      }
      if (needed <= boxCount) {
        high = middle;
      } else {
        low = middle + 1;
      }
    }
    std::printf("%d\n", low);
  }
  return 0;
}
