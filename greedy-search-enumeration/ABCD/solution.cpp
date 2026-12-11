#include <cstdio>

int main() {
  int n;
  static char first[100005];
  static char second[100005];
  while (std::scanf("%d", &n) == 1) {
    if (n < 1) return 0;
    if (std::scanf("%100000s", first) != 1) return 0;
    int previous = -1;
    for (int pair = 0; pair < n; pair++) {
      const int left = first[2 * pair] - 'A';
      const int right = first[2 * pair + 1] - 'A';
      int low = -1;
      int high = -1;
      for (int color = 0; color < 4; color++) {
        if (color == left || color == right) continue;
        if (low < 0) {
          low = color;
        } else {
          high = color;
        }
      }
      if (low != previous) {
        second[2 * pair] = static_cast<char>('A' + low);
        second[2 * pair + 1] = static_cast<char>('A' + high);
        previous = high;
      } else {
        second[2 * pair] = static_cast<char>('A' + high);
        second[2 * pair + 1] = static_cast<char>('A' + low);
        previous = low;
      }
    }
    second[2 * n] = '\0';
    std::printf("%s\n", second);
  }
  return 0;
}
