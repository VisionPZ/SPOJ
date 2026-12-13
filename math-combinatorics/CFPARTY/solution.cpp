#include <cstdio>

int main() {
  int testCount;
  if (std::scanf("%d", &testCount) != 1) return 0;
  while (testCount--) {
    int people;
    if (std::scanf("%d", &people) != 1) return 0;
    std::printf("%d\n", people > 2 ? people - 2 : 0);
  }
  return 0;
}
