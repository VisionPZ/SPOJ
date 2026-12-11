#include <cstdio>

int main() {
  int people, step;
  while (std::scanf("%d %d", &people, &step) == 2 && (people != 0 || step != 0)) {
    int survivor = 0;
    for (int count = 2; count <= people; count++) survivor = (survivor + step) % count;
    std::printf("%d %d %d\n", people, step, survivor + 1);
  }
  return 0;
}
