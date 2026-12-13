#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int testCount = 0;
  if (std::scanf("%d", &testCount) != 1) {
    return 0;
  }
  std::vector<int> queries(testCount);
  int limit = 0;
  for (int index = 0; index < testCount; index++) {
    if (std::scanf("%d", &queries[index]) != 1) {
      return 0;
    }
    limit = std::max(limit, queries[index]);
  }
  std::vector<char> composite(limit + 1, 0);
  for (int value = 2; value <= limit / value; value++) {
    if (composite[value] != 0) {
      continue;
    }
    for (long long multiple = 1LL * value * value; multiple <= limit;
         multiple += value) {
      composite[static_cast<std::size_t>(multiple)] = 1;
    }
  }
  std::vector<int> primeCount(limit + 1, 0);
  for (int value = 2; value <= limit; value++) {
    primeCount[value] =
        primeCount[value - 1] + (composite[value] == 0 ? 1 : 0);
  }
  for (int index = 0; index < testCount; index++) {
    const int n = queries[index];
    std::printf("%d\n", primeCount[n] - primeCount[n / 2]);
  }
  return 0;
}
