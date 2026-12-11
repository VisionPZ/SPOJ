#include <cstdio>
#include <unordered_map>

int main() {
  int operationCount;
  if (std::scanf("%d", &operationCount) != 1) return 0;
  std::unordered_map<long long, int> counts;
  counts.reserve(operationCount * 2);
  int distinct = 0;
  int repeated = 0;
  char operation[16];
  for (int index = 0; index < operationCount; index++) {
    long long value;
    if (std::scanf("%15s %lld", operation, &value) != 2) return 0;
    int &count = counts[value];
    if (operation[0] == 'i') {
      if (count == 0) distinct++;
      if (count == 1) repeated++;
      count++;
    } else if (count > 0) {
      count--;
      if (count == 0) distinct--;
      if (count == 1) repeated--;
    }
    const bool homogeneous = repeated > 0;
    const bool heterogeneous = distinct > 1;
    if (homogeneous && heterogeneous) {
      std::printf("both\n");
    } else if (homogeneous) {
      std::printf("homo\n");
    } else if (heterogeneous) {
      std::printf("hetero\n");
    } else {
      std::printf("neither\n");
    }
  }
  return 0;
}
