#include <algorithm>
#include <cstdio>
#include <cstring>

static const int maxLength = 5005;
static int previous[maxLength];
static int current[maxLength];
static char text[maxLength];

int main() {
  int length;
  if (std::scanf("%d %5004s", &length, text) != 2) return 0;
  for (int first = 1; first <= length; first++) {
    current[0] = 0;
    for (int second = 1; second <= length; second++) {
      if (text[first - 1] == text[length - second]) {
        current[second] = previous[second - 1] + 1;
      } else {
        current[second] = std::max(previous[second], current[second - 1]);
      }
    }
    std::memcpy(previous, current, sizeof(int) * (length + 1));
  }
  std::printf("%d\n", length - previous[length]);
  return 0;
}
