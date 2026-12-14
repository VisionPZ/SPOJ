#include <cstdio>
#include <string>

int main() {
  char initial[8];
  if (std::scanf("%7s", initial) != 1) return 0;
  std::string ball = initial;
  int swaps;
  if (std::scanf("%d", &swaps) != 1) return 0;
  for (int index = 0; index < swaps; index++) {
    char first[8];
    char second[8];
    if (std::scanf("%7s %7s", first, second) != 2) return 0;
    if (ball == first) {
      ball = second;
    } else if (ball == second) {
      ball = first;
    }
  }
  if (swaps < 10) {
    std::printf("%s\n", ball.c_str());
  }
  return 0;
}
