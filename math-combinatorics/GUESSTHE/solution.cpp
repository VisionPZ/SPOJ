#include <cstdio>
#include <cstring>
#include <numeric>

int main() {
  char clues[32];
  while (std::scanf("%31s", clues) == 1) {
    if (clues[0] == '*') break;
    const int length = static_cast<int>(std::strlen(clues));
    long long value = 1;
    for (int index = 0; index < length; index++) {
      if (clues[index] == 'Y') value = std::lcm(value, static_cast<long long>(index + 1));
    }
    bool possible = true;
    for (int index = 0; index < length; index++) {
      if (clues[index] == 'N' && value % (index + 1) == 0) {
        possible = false;
        break;
      }
    }
    std::printf("%lld\n", possible ? value : -1);
  }
  return 0;
}
