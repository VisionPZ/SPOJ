#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    long long a;
    long long b;
    char slash;
    if (std::scanf("%lld %c %lld", &a, &slash, &b) != 3) return 0;
    if (slash != '/') return 0;
    char buffer[4096];
    int length = 0;
    while (a != b) {
      if (a > b) {
        buffer[length++] = 'R';
        long long difference = a - b;
        a = b;
        b = difference;
      } else {
        buffer[length++] = 'L';
        long long difference = b - a;
        b = a;
        a = difference;
      }
      if (length == static_cast<int>(sizeof buffer)) {
        if (std::fwrite(buffer, 1, length, stdout) != static_cast<size_t>(length)) return 0;
        length = 0;
      }
    }
    buffer[length++] = '\n';
    if (std::fwrite(buffer, 1, length, stdout) != static_cast<size_t>(length)) return 0;
  }
  return 0;
}
