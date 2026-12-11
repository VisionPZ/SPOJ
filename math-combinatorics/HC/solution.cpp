#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  char name[8];
  while (caseCount--) {
    int coinCount;
    if (std::scanf("%d", &coinCount) != 1) return 0;
    int parity = 0;
    for (int index = 0; index < coinCount; index++) {
      if (std::scanf("%7s", name) != 1) return 0;
      if (name[0] == 'l') parity ^= 1;
    }
    std::printf("%s\n", parity ? "lxh" : "hhb");
  }
  return 0;
}
