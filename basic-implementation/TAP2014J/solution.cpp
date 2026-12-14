#include <cstdio>
#include <vector>

int main() {
  int lineCount;
  if (std::scanf("%d", &lineCount) != 1) return 0;
  std::vector<int> values(lineCount);
  for (int index = 0; index < lineCount; index++) {
    if (std::scanf("%d", &values[index]) != 1) return 0;
  }
  std::vector<char> reachable(lineCount + 1, 0);
  reachable[lineCount] = 1;
  for (int position = lineCount - 1; position >= 0; position--) {
    int next = position + 1 + values[position];
    if (next <= lineCount && reachable[next]) reachable[position] = 1;
  }
  for (int first = 1; first <= lineCount; first++) {
    if (reachable[first]) std::printf("%d\n", first);
  }
  return 0;
}
