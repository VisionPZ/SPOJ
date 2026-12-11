#include <cstdio>

int main() {
  char token[16];
  while (std::scanf("%15s", token) == 1) {
    const int first = token[0] - '0';
    const int second = token[1] - '0';
    int zeros = 0;
    std::sscanf(token + 3, "%d", &zeros);
    if (first == 0 && second == 0 && zeros == 0) break;
    long long persons = first * 10 + second;
    for (int index = 0; index < zeros; index++) persons *= 10;
    long long highest = 1;
    while (highest * 2 <= persons) highest *= 2;
    std::printf("%lld\n", 2 * (persons - highest) + 1);
  }
  return 0;
}
