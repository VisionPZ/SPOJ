#include <cstdio>
#include <cstring>

static char text[100005];
static char combined[200010];
static int failure[200010];

int main() {
  while (std::scanf("%100000s", text) == 1) {
    const int length = static_cast<int>(std::strlen(text));
    int position = 0;
    for (int index = length - 1; index >= 0; index--) combined[position++] = text[index];
    combined[position++] = '#';
    for (int index = 0; index < length; index++) combined[position++] = text[index];
    failure[0] = 0;
    for (int index = 1; index < position; index++) {
      int border = failure[index - 1];
      while (border > 0 && combined[index] != combined[border]) border = failure[border - 1];
      if (combined[index] == combined[border]) border++;
      failure[index] = border;
    }
    const int palindromicSuffix = failure[position - 1];
    std::printf("%s", text);
    for (int index = length - palindromicSuffix - 1; index >= 0; index--) {
      std::putchar(text[index]);
    }
    std::putchar('\n');
  }
  return 0;
}
