#include <cstdio>
#include <cstring>

namespace {
constexpr int maxLength = 1000005;
char text[maxLength];
int z[maxLength];
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    if (std::scanf("%s", text) != 1) return 0;
    const int length = static_cast<int>(std::strlen(text));
    for (int low = 0, high = length - 1; low < high; low++, high--) {
      const char temporary = text[low];
      text[low] = text[high];
      text[high] = temporary;
    }
    z[0] = length;
    int windowLeft = 0;
    int windowRight = 0;
    for (int index = 1; index < length; index++) {
      int match = 0;
      if (index < windowRight) {
        const int reach = windowRight - index;
        const int known = z[index - windowLeft];
        match = known < reach ? known : reach;
      }
      while (index + match < length && text[match] == text[index + match]) match++;
      z[index] = match;
      if (index + match > windowRight) {
        windowLeft = index;
        windowRight = index + match;
      }
    }
    int queryCount;
    if (std::scanf("%d", &queryCount) != 1) return 0;
    for (int query = 0; query < queryCount; query++) {
      int position;
      if (std::scanf("%d", &position) != 1) return 0;
      std::printf("%d\n", z[length - position]);
    }
  }
  return 0;
}
