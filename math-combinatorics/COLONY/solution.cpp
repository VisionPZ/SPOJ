#include <cstdio>

int main() {
  int year;
  unsigned long long position;
  if (std::scanf("%d", &year) != 1) return 0;
  if (std::scanf("%llu", &position) != 1) return 0;
  int oneBits = __builtin_popcountll(position);
  std::printf("%s\n", ((year + oneBits) & 1) == 0 ? "red" : "blue");
  return 0;
}
