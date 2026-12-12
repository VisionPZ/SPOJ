#include <cstdio>
#include <vector>

using Big = __int128_t;

static void printBig(Big value) {
  if (value == 0) {
    std::printf("0\n");
    return;
  }
  char digits[64];
  int count = 0;
  while (value > 0) {
    digits[count++] = char('0' + int(value % 10));
    value /= 10;
  }
  for (int index = count - 1; index >= 0; index--) std::putchar(digits[index]);
  std::putchar('\n');
}

int main() {
  while (true) {
    int girlfriendCount;
    int giftCount;
    if (std::scanf("%d %d", &girlfriendCount, &giftCount) != 2) return 0;
    if (girlfriendCount == 0 && giftCount == 0) break;
    std::vector<Big> ways(giftCount + 1, 0);
    ways[0] = 1;
    for (int person = 0; person < girlfriendCount; person++) {
      int low;
      int high;
      if (std::scanf("%d %d", &low, &high) != 2) return 0;
      if (low > giftCount) low = giftCount + 1;
      if (high > giftCount) high = giftCount;
      std::vector<Big> prefix(giftCount + 1, 0);
      for (int gifts = 0; gifts <= giftCount; gifts++) {
        prefix[gifts] = ways[gifts] + (gifts > 0 ? prefix[gifts - 1] : 0);
      }
      std::vector<Big> next(giftCount + 1, 0);
      if (low <= high) {
        for (int gifts = 0; gifts <= giftCount; gifts++) {
          int right = gifts - low;
          int left = gifts - high - 1;
          Big total = 0;
          if (right >= 0) total += prefix[right];
          if (left >= 0) total -= prefix[left];
          next[gifts] = total;
        }
      }
      ways.swap(next);
    }
    printBig(ways[giftCount]);
  }
  return 0;
}
