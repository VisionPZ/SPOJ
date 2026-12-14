#include <cstdio>
#include <cstring>

int main() {
  char text[32];
  if (std::scanf("%31s", text) != 1) return 0;
  int length = static_cast<int>(std::strlen(text));
  long long ways[32] = {0};
  ways[0] = 1;
  for (int index = 0; index < length; index++) {
    if (ways[index] == 0) continue;
    ways[index + 1] += ways[index];
    if (index + 1 < length && text[index] != '0') {
      int value = (text[index] - '0') * 10 + (text[index + 1] - '0');
      if (value <= 20) ways[index + 2] += ways[index];
    }
  }
  std::printf("%lld\n", ways[length]);
  return 0;
}
