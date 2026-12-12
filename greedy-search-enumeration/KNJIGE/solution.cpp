#include <cstdio>
#include <vector>

int main() {
  int bookCount;
  if (std::scanf("%d", &bookCount) != 1) return 0;
  std::vector<int> position(bookCount + 1);
  for (int index = 0; index < bookCount; index++) {
    int book;
    if (std::scanf("%d", &book) != 1) return 0;
    position[book] = index;
  }
  int expected = bookCount;
  while (expected > 1 && position[expected - 1] < position[expected]) {
    expected--;
  }
  std::printf("%d\n", expected - 1);
  return 0;
}
