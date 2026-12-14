#include <cstdio>

int main() {
  const int limit = 10000;
  static int ways[limit + 1];
  ways[0] = 1;
  for (int b = 0; b * b <= limit; b++) {
    for (int c = 0; c <= b; c++) {
      if (b + c == 0) continue;
      for (int a = b; a * (b + c) + b * c <= limit; a++) {
        ways[a * (b + c) + b * c]++;
      }
    }
  }
  int n;
  while (std::scanf("%d", &n) == 1 && n != -1) {
    if (n >= 0 && n <= limit) std::printf("%d\n", ways[n]);
  }
  return 0;
}
