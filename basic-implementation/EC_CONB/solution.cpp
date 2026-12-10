#include <cstdio>

static int reverseBits(int value) {
  int result = 0;
  while (value) {
    result = (result << 1) | (value & 1);
    value >>= 1;
  }
  return result;
}

int main() {
  int count;
  if (std::scanf("%d", &count) != 1) return 0;
  for (int index = 0; index < count; index++) {
    int value;
    if (std::scanf("%d", &value) != 1) return 0;
    std::printf("%d\n", (value & 1) ? value : reverseBits(value));
  }
  return 0;
}
