#include <cstdio>
#include <cstring>

static char text[500002];
static int failure[500002];

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int repeats;
    if (std::scanf("%500000s %d", text, &repeats) != 2) return 0;
    int length = static_cast<int>(std::strlen(text));
    failure[0] = 0;
    for (int index = 1; index < length; index++) {
      int border = failure[index - 1];
      while (border > 0 && text[index] != text[border]) {
        border = failure[border - 1];
      }
      if (text[index] == text[border]) {
        border++;
      }
      failure[index] = border;
    }
    long long answer = static_cast<long long>(length) +
                       static_cast<long long>(repeats - 1) *
                           (length - failure[length - 1]);
    std::printf("%lld\n", answer);
  }
  return 0;
}
