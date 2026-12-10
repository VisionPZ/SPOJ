#include <algorithm>
#include <cstdio>

int main() {
  int girls, boys;
  while (std::scanf("%d %d", &girls, &boys) == 2) {
    if (girls == -1 && boys == -1) break;
    const int larger = std::max(girls, boys);
    const int smaller = std::min(girls, boys);
    const int answer = smaller == 0 ? larger : (larger + smaller) / (smaller + 1);
    std::printf("%d\n", answer);
  }
  return 0;
}
