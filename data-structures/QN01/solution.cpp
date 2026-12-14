#include <cstdio>
#include <vector>

int main() {
  int elementCount;
  if (std::scanf("%d", &elementCount) != 1) return 0;
  std::vector<unsigned int> prefixXor(elementCount + 1, 0);
  for (int index = 1; index <= elementCount; index++) {
    unsigned int value;
    if (std::scanf("%u", &value) != 1) return 0;
    prefixXor[index] = prefixXor[index - 1] ^ value;
  }
  unsigned int bestXor = 0;
  int bestLeft = 0;
  int bestRight = 0;
  for (int left = 1; left <= elementCount; left++) {
    for (int right = left; right <= elementCount; right++) {
      unsigned int current = prefixXor[right] ^ prefixXor[left - 1];
      if (bestLeft == 0 || current > bestXor) {
        bestXor = current;
        bestLeft = left;
        bestRight = right;
      }
    }
  }
  std::printf("%u\n%d %d\n", bestXor, bestLeft, bestRight);
  return 0;
}
