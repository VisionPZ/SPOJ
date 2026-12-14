#include <cstdio>

int main() {
  int lineCount;
  if (std::scanf("%d", &lineCount) != 1) return 0;
  int current[1024];
  for (int index = 0; index < lineCount; index++) {
    if (std::scanf("%d", &current[index]) != 1) return 0;
  }
  int added = 0;
  int removed = 0;
  int commands = 0;
  for (int index = 0; index < lineCount; index++) {
    int target;
    if (std::scanf("%d", &target) != 1) return 0;
    int delta = target - current[index];
    int add = delta > 0 ? delta : 0;
    int remove = delta < 0 ? -delta : 0;
    if (add > added) commands += add - added;
    if (remove > removed) commands += remove - removed;
    added = add;
    removed = remove;
  }
  std::printf("%d\n", commands);
  return 0;
}
