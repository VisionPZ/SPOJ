#include <cstdio>

static const int capacity = 200000;
static int values[capacity];

int main() {
  int count = 0;
  for (int value = 2; value < capacity; value++) values[count++] = value;
  for (int index = 0; index < count; index++) {
    const int step = values[index];
    if (step > count) break;
    int write = index + 1;
    int rank = 0;
    for (int read = index + 1; read < count; read++) {
      rank++;
      if (rank % step == 0) continue;
      values[write++] = values[read];
    }
    count = write;
  }
  int query;
  while (std::scanf("%d", &query) == 1 && query != 0) {
    std::printf("%d\n", values[query - 1]);
  }
  return 0;
}
