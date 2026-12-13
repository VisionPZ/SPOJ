#include <cstdio>
#include <vector>

int main() {
  std::vector<int> stack;
  stack.reserve(100000);
  int height;
  int length;
  int caseNumber = 0;
  while (std::scanf("%d", &length) == 1) {
    if (length == 0) break;
    stack.clear();
    int buildings = 0;
    for (int index = 0; index < length; index++) {
      if (std::scanf("%d", &height) != 1) return 0;
      while (!stack.empty() && stack.back() > height) stack.pop_back();
      if (height > 0 && (stack.empty() || stack.back() < height)) {
        stack.push_back(height);
        buildings++;
      }
    }
    std::printf("Case %d: %d\n", ++caseNumber, buildings);
  }
  return 0;
}
