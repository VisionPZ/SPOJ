#include <cmath>
#include <cstdio>

int main() {
  int length;
  while (std::scanf("%d", &length) == 1 && length != 0) {
    std::printf("%.2f\n", length * length / (2 * std::acos(-1.0)));
  }
  return 0;
}
