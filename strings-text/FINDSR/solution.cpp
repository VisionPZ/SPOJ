#include <cstdio>
#include <cstring>

int main() {
  static char text[100005];
  static int failure[100005];
  while (std::scanf("%100004s", text) == 1) {
    if (text[0] == '*' && text[1] == 0) break;
    const int length = static_cast<int>(std::strlen(text));
    failure[0] = 0;
    for (int index = 1; index < length; index++) {
      int border = failure[index - 1];
      while (border > 0 && text[index] != text[border]) border = failure[border - 1];
      if (text[index] == text[border]) border++;
      failure[index] = border;
    }
    const int period = length - failure[length - 1];
    std::printf("%d\n", length % period == 0 ? length / period : 1);
  }
  return 0;
}
