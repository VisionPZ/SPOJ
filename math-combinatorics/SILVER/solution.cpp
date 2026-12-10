#include <cstdio>

int main() {
  int length;
  while (std::scanf("%d", &length) == 1 && length != 0) {
    int cuts = 0;
    while ((1 << (cuts + 1)) <= length) cuts++;
    std::printf("%d\n", cuts);
  }
  return 0;
}
