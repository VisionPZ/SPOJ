#include <algorithm>
#include <cstdio>

int main() {
  int ones = 0;
  int onesEights = 0;
  int onesEightsZeros = 0;
  int full = 0;
  int current;
  while ((current = std::getchar()) != EOF) {
    if (current == '1') {
      ones++;
    } else if (current == '8') {
      if (ones > 0 || onesEights > 0) onesEights = std::max(onesEights, ones) + 1;
    } else if (current == '0') {
      if (onesEights > 0 || onesEightsZeros > 0) {
        onesEightsZeros = std::max(onesEightsZeros, onesEights) + 1;
      }
    } else if (current == '7') {
      if (onesEightsZeros > 0 || full > 0) full = std::max(full, onesEightsZeros) + 1;
    }
  }
  std::printf("%d\n", full);
  return 0;
}
