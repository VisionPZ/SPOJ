#include <cstdio>
#include <deque>
#include <vector>

int main() {
  int elementCount;
  if (std::scanf("%d", &elementCount) != 1) return 0;
  std::vector<int> values(elementCount);
  for (int index = 0; index < elementCount; index++) {
    if (std::scanf("%d", &values[index]) != 1) return 0;
  }
  int windowSize;
  if (std::scanf("%d", &windowSize) != 1) return 0;
  std::deque<int> window;
  for (int index = 0; index < elementCount; index++) {
    while (!window.empty() && values[window.back()] <= values[index]) window.pop_back();
    window.push_back(index);
    if (window.front() <= index - windowSize) window.pop_front();
    if (index + 1 >= windowSize) {
      std::printf(index + 1 == windowSize ? "%d" : " %d", values[window.front()]);
    }
  }
  std::printf("\n");
  return 0;
}
