#include <cstdio>
#include <cstring>
#include <vector>

int main() {
  const int capacity = 1048578;
  std::vector<char> text(capacity);
  std::vector<int> border(capacity);
  long long length;
  while (std::scanf("%lld", &length) == 1) {
    if (std::scanf("%1048577s", text.data()) != 1) return 0;
    if (length == -1 && text[0] == '*' && text[1] == '\0') break;
    int size = static_cast<int>(std::strlen(text.data()));
    border[0] = 0;
    for (int index = 1; index < size; index++) {
      int fallback = border[index - 1];
      while (fallback > 0 && text[index] != text[fallback]) fallback = border[fallback - 1];
      if (text[index] == text[fallback]) fallback++;
      border[index] = fallback;
    }
    long long answer = 0;
    if (length >= size) {
      int period = size - border[size - 1];
      answer = 1 + (length - size) / period;
    }
    std::printf("%lld\n", answer);
  }
  return 0;
}
