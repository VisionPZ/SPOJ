#include <cstdint>
#include <cstdio>
#include <vector>

int main() {
  std::vector<int> queries;
  int number;
  while (std::scanf("%d", &number) == 1 && number != 0) {
    queries.push_back(number);
  }
  int limit = 0;
  for (int query : queries) {
    if (query > limit) {
      limit = query;
    }
  }
  std::vector<std::uint16_t> oddDivisorCount(limit / 2 + 1, 0);
  for (int divisor = 1; divisor <= limit; divisor += 2) {
    for (int multiple = divisor; multiple <= limit; multiple += 2 * divisor) {
      oddDivisorCount[multiple / 2]++;
    }
  }
  for (int query : queries) {
    int oddPart = query;
    while (oddPart % 2 == 0) {
      oddPart /= 2;
    }
    std::printf("%d\n", 2 * oddDivisorCount[oddPart / 2]);
  }
  return 0;
}
