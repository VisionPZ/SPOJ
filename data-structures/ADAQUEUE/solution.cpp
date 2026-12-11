#include <cstdio>
#include <cstring>
#include <deque>

int main() {
  int queryCount;
  if (std::scanf("%d", &queryCount) != 1) return 0;
  std::deque<int> items;
  bool reversed = false;
  char command[16];
  while (queryCount--) {
    if (std::scanf("%15s", command) != 1) return 0;
    if (std::strcmp(command, "reverse") == 0) {
      reversed = !reversed;
    } else if (std::strcmp(command, "front") == 0 || std::strcmp(command, "back") == 0) {
      const bool fromFront = (std::strcmp(command, "front") == 0) != reversed;
      if (items.empty()) {
        std::printf("No job for Ada?\n");
      } else if (fromFront) {
        std::printf("%d\n", items.front());
        items.pop_front();
      } else {
        std::printf("%d\n", items.back());
        items.pop_back();
      }
    } else {
      int value;
      if (std::scanf("%d", &value) != 1) return 0;
      const bool atBack = (std::strcmp(command, "push_back") == 0) != reversed;
      if (atBack) {
        items.push_back(value);
      } else {
        items.push_front(value);
      }
    }
  }
  return 0;
}
