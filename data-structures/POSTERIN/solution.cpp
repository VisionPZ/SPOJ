#include <cstdio>

int main() {
  int buildingCount;
  if (std::scanf("%d", &buildingCount) != 1) return 0;
  static int heightStack[250002];
  int top = 0;
  heightStack[0] = 0;
  long long posterCount = 0;
  for (int index = 0; index < buildingCount; index++) {
    int width;
    int height;
    if (std::scanf("%d %d", &width, &height) != 2) return 0;
    (void)width;
    while (top > 0 && heightStack[top] > height) top--;
    if (heightStack[top] < height) {
      heightStack[++top] = height;
      posterCount++;
    }
  }
  std::printf("%lld\n", posterCount);
  return 0;
}
